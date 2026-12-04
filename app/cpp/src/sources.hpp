// sources.hpp - the same input paths as py/sources.py, verified on this board (see the notes there).
#pragma once

#include <opencv2/imgcodecs.hpp>
#include <opencv2/imgproc.hpp>
#include <opencv2/videoio.hpp>

#include <cstdio>
#include <memory>
#include <stdexcept>
#include <string>

class FrameSource {
public:
    std::string name;
    bool live = false;
    virtual ~FrameSource() = default;
    virtual bool read(cv::Mat& bgr) = 0;
};

class ImageSource : public FrameSource {
    cv::Mat img_;
    bool done_ = false;

public:
    explicit ImageSource(const std::string& path) : img_(cv::imread(path))
    {
        if (img_.empty())
            throw std::runtime_error("cannot read " + path);
        name = "image " + path;
    }
    bool read(cv::Mat& bgr) override
    {
        if (done_)
            return false;
        done_ = true;
        bgr = img_.clone();
        return true;
    }
};

// OpenCV + GStreamer with an NV12 appsink: OpenCV 4.2 hands over one (h*3/2) x w plane.
// lazy (network streams): VideoCapture::open() blocks until data arrives, so open in the reader thread.
class GstSource : public FrameSource {
    cv::VideoCapture cap_;
    cv::Mat raw_;
    std::string pipeline_;
    bool opened_ = false;

public:
    GstSource(const std::string& pipeline, const std::string& title, bool is_live, bool lazy = false)
        : pipeline_(pipeline)
    {
        name = title;
        live = is_live;
        if (!lazy)
            open();
    }
    void open()
    {
        if (!cap_.open(pipeline_, cv::CAP_GSTREAMER))
            throw std::runtime_error("GStreamer could not open: " + pipeline_);
        opened_ = true;
    }
    bool read(cv::Mat& bgr) override
    {
        if (!opened_) {
            try {
                open();
            } catch (const std::exception& e) {
                fprintf(stderr, "%s\n", e.what());
                return false;
            }
        }
        if (!cap_.read(raw_) || raw_.empty())
            return false;
        if (raw_.channels() == 1)
            cv::cvtColor(raw_, bgr, cv::COLOR_YUV2BGR_NV12);
        else
            bgr = raw_.clone();
        return true;
    }
};

// rkisp main path: v4l2-ctl streams NV12 with 4 buffers (30 fps on kernel #31 and #32).
class PipeSource : public FrameSource {
    FILE* pipe_ = nullptr;
    cv::Mat nv12_;

public:
    PipeSource(const std::string& dev, int w, int h) : nv12_(h * 3 / 2, w, CV_8UC1)
    {
        std::string cmd = "exec v4l2-ctl -d " + dev + " --set-fmt-video=width=" + std::to_string(w) +
                          ",height=" + std::to_string(h) +
                          ",pixelformat=NV12 --stream-mmap=4 --stream-count=0 --stream-to=- 2>/dev/null";
        pipe_ = popen(cmd.c_str(), "r");
        if (!pipe_)
            throw std::runtime_error("cannot start " + cmd);
        name = "rkisp " + dev + " " + std::to_string(w) + "x" + std::to_string(h) + " via v4l2-ctl";
        live = true;
    }
    ~PipeSource() override
    {
        if (pipe_)
            pclose(pipe_);
    }
    bool read(cv::Mat& bgr) override
    {
        size_t need = nv12_.total();
        if (fread(nv12_.data, 1, need, pipe_) != need)
            return false;
        cv::cvtColor(nv12_, bgr, cv::COLOR_YUV2BGR_NV12);
        return true;
    }
};

class CvSource : public FrameSource {
    cv::VideoCapture cap_;

public:
    CvSource(const std::string& dev, int w, int h)
    {
        if (!cap_.open(dev, cv::CAP_V4L2))
            throw std::runtime_error("cannot open " + dev);
        cap_.set(cv::CAP_PROP_FRAME_WIDTH, w);
        cap_.set(cv::CAP_PROP_FRAME_HEIGHT, h);
        name = dev + " via cv::CAP_V4L2";
        live = true;
    }
    bool read(cv::Mat& bgr) override { return cap_.read(bgr); }
};

inline bool ends_with(const std::string& s, const std::string& e)
{
    return s.size() >= e.size() && s.compare(s.size() - e.size(), e.size(), e) == 0;
}

inline bool starts_with(const std::string& s, const std::string& p) { return s.rfind(p, 0) == 0; }

inline std::string v4l2_driver(const std::string& dev)
{
    std::string cmd = "v4l2-ctl -d " + dev + " -D 2>/dev/null | grep 'Driver name'";
    FILE* p = popen(cmd.c_str(), "r");
    char buf[256] = "";
    if (p) {
        if (!fgets(buf, sizeof(buf), p))
            buf[0] = 0;
        pclose(p);
    }
    return buf;
}

// w/h = 0 keeps the original size for files/streams; cameras get a sensible default.
inline std::unique_ptr<FrameSource> open_source(const std::string& spec, int w = 0, int h = 0,
                                                bool realtime = false)
{
    const std::string dec = "h264parse ! video/x-h264,alignment=au ! mppvideodec" +
                            (w ? " width=" + std::to_string(w) + " height=" + std::to_string(h) : std::string());
    const std::string live_sink = " ! video/x-raw,format=NV12 ! appsink drop=true max-buffers=1 sync=false";
    if (starts_with(spec, "/dev/video")) {
        if (v4l2_driver(spec).find("rkisp") != std::string::npos)
            return std::make_unique<PipeSource>(spec, w ? w : 1280, h ? h : 960);
        return std::make_unique<CvSource>(spec, w ? w : 640, h ? h : 480);
    }
    if (starts_with(spec, "udp://")) {
        std::string port = spec.substr(spec.rfind(':') + 1);
        return std::make_unique<GstSource>(
            "udpsrc port=" + port + " buffer-size=4194304 caps=\"video/mpegts,systemstream=(boolean)true\" ! "
            "tsdemux ! " + dec + live_sink, "UDP MPEG-TS :" + port, true, true);
    }
    if (starts_with(spec, "rtsp://"))
        return std::make_unique<GstSource>("rtspsrc location=" + spec + " latency=200 ! rtph264depay ! " +
                                           dec + live_sink, "RTSP " + spec, true, true);
    if (ends_with(spec, ".jpg") || ends_with(spec, ".png") || ends_with(spec, ".jpeg"))
        return std::make_unique<ImageSource>(spec);
    std::string sink = realtime ? " ! video/x-raw,format=NV12 ! appsink drop=true max-buffers=1 sync=true"
                                : " ! video/x-raw,format=NV12 ! appsink max-buffers=2 sync=false";
    return std::make_unique<GstSource>("filesrc location=" + spec + " ! qtdemux ! " + dec + sink,
                                       "file " + spec + " via mppvideodec", realtime);
}
