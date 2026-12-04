// yolo_cpp.cpp - L12: the C++ version of py/detect.py (OpenCV C++ + RKNN C API, int8 outputs, threads).
//
//   ./build/yolo_cpp assets/bus.jpg
//   ./build/yolo_cpp assets/test.mp4 --size 1280x720 --workers 2
//   ./build/yolo_cpp /dev/video0 --workers 2 --show          (window on the HDMI desktop, DISPLAY=:0)
#include <opencv2/highgui.hpp>
#include <opencv2/imgcodecs.hpp>

#include <cstdlib>
#include <fstream>
#include <iostream>
#include <numeric>

#include "pipeline.hpp"

static std::vector<std::string> load_labels(const std::string& path)
{
    std::vector<std::string> v;
    std::ifstream f(path);
    for (std::string line; std::getline(f, line);)
        if (!line.empty())
            v.push_back(line);
    return v;
}

static void draw(cv::Mat& img, const std::vector<Det>& dets, const std::vector<std::string>& labels)
{
    for (const auto& d : dets) {
        cv::Scalar c((d.cls * 67) % 200 + 55, (d.cls * 131) % 200 + 55, (d.cls * 199) % 200 + 55);
        cv::rectangle(img, cv::Point(d.x1, d.y1), cv::Point(d.x2, d.y2), c, 2);
        char text[64];
        snprintf(text, sizeof(text), "%s %.2f", labels[d.cls].c_str(), d.score);
        cv::putText(img, text, cv::Point(d.x1 + 2, std::max(14.f, d.y1 - 4)), cv::FONT_HERSHEY_SIMPLEX, 0.55, c, 2);
    }
}

static double median(std::vector<double> v)
{
    if (v.empty())
        return 0;
    std::nth_element(v.begin(), v.begin() + v.size() / 2, v.end());
    return v[v.size() / 2];
}

int main(int argc, char** argv)
{
    if (argc < 2) {
        std::cerr << "usage: yolo_cpp SOURCE [--model yolov8n|yolov5s|yolov5s-demo] [--conf 0.25] [--size WxH]\n"
                     "                [--workers N] [--frames N] [--seconds S] [--realtime] [--show] [--save out.jpg]\n";
        return 1;
    }
    std::string source = argv[1], model = "yolov8n", save;
    float conf = 0.25f;
    double seconds = 0;
    int w = 0, h = 0, workers = 1, max_frames = 0;
    bool show = false, realtime = false;
    for (int i = 2; i < argc; i++) {
        std::string a = argv[i];
        auto next = [&] { return std::string(i + 1 < argc ? argv[++i] : ""); };
        if (a == "--model") model = next();
        else if (a == "--conf") conf = std::stof(next());
        else if (a == "--size") sscanf(next().c_str(), "%dx%d", &w, &h);
        else if (a == "--workers") workers = std::stoi(next());
        else if (a == "--frames") max_frames = std::stoi(next());
        else if (a == "--seconds") seconds = std::stod(next());
        else if (a == "--realtime") realtime = true;
        else if (a == "--show") show = true;
        else if (a == "--save") save = next();
    }
    if (!(conf > 0 && conf < 1)) {
        std::cerr << "--conf must be between 0 and 1 (got " << conf << ")\n";
        return 1;
    }
    if (show && !getenv("DISPLAY"))
        setenv("DISPLAY", ":0", 1);
    auto labels = load_labels("assets/coco80.txt");
    try {
        auto src = open_source(source, w, h, realtime);
        std::string src_name = src->name;
        Pipeline pipe(std::move(src), model, workers, conf, max_frames);
        std::cout << "source: " << src_name << " | model: " << model << " | workers: " << workers << std::endl;
        std::vector<double> prep, npu, run, post, lat;
        Result r, last;
        int n = 0;
        auto t0 = std::chrono::steady_clock::now(), t_frame = t0, t_said = t0, t_first = t0;
        for (int got; (got = pipe.next(r)) != Pipeline::END;) {
            if (seconds > 0 && ms_since(t0) >= seconds * 1000)
                break;
            if (got == Pipeline::TIMEOUT) {               // live source silent for 0.5 s
                if (ms_since(t_frame) > 3000 && ms_since(t_said) > 3000) {
                    std::cout << "waiting for frames from " << src_name << " ..." << std::endl;
                    t_said = std::chrono::steady_clock::now();
                }
                continue;
            }
            t_frame = std::chrono::steady_clock::now();
            if (n == 0)
                t_first = t_frame;
            n++;
            if (n > 5 || max_frames == 1 || n == 1) {
                prep.push_back(r.prep_ms);
                npu.push_back(r.npu_ms);
                run.push_back(r.run_ms);
                post.push_back(r.post_ms);
                lat.push_back(r.latency_ms);
            }
            draw(r.frame, r.dets, labels);
            if (show) {
                cv::imshow("yolo_cpp", r.frame);
                int k = cv::waitKey(1) & 0xff;
                if (k == 'q' || k == 27)
                    break;
            }
            last = r;
        }
        if (!pipe.error().empty())
            throw std::runtime_error(pipe.error());
        if (show && n == 1 && src_name.rfind("image", 0) == 0) {
            std::cout << "photo shown, press any key in the window to quit" << std::endl;
            cv::waitKey(0);
        }
        double sec = n > 1 ? std::chrono::duration<double>(t_frame - t_first).count() : 0;
        pipe.stop();
        if (!save.empty() && !last.frame.empty())
            cv::imwrite(save, last.frame);
        if (n == 1)
            for (const auto& d : last.dets)
                printf("  %-12s %.2f  [%4.0f %4.0f %4.0f %4.0f]\n", labels[d.cls].c_str(), d.score, d.x1, d.y1, d.x2, d.y2);
        printf("frames %d processed, %d read, %d dropped | %.1f frames/s (first to last frame, %.1f s)\n", n,
               pipe.read_count(), pipe.dropped(), sec > 0 ? (n - 1) / sec : 0.0, sec);
        printf("median ms: prep %.2f | npu set+run+get %.2f (NPU run %.2f) | post %.2f | latency %.1f\n",
               median(prep), median(npu), median(run), median(post), median(lat));
    } catch (const std::exception& e) {
        std::cerr << "error: " << e.what() << std::endl;
        return 1;
    }
    return 0;
}
