"""Open any input the labs use and read BGR frames, using the paths verified on this board.

  still image      assets/bus.jpg
  video file       assets/test.mp4             GStreamer: VPU decode (mppvideodec) -> NV12 -> cv2.cvtColor
  live UDP         udp://:5000                 MPEG-TS pushed by the PC (L09)
  RTSP             rtsp://host:8554/stream     H.264 RTSP camera or server
  HTTP             http://host/x.ts            MPEG-TS over HTTP
  OV8858 camera    /dev/video0 (rkisp_mainpath, auto-detected)
  USB camera       /dev/video9 (uvcvideo, auto-detected)

Board facts behind the choices (see TEACHER_GUIDE.md section 4):
  * cv2.VideoCapture(file, CAP_FFMPEG) stops after ~42 of 240 frames here: the board's FFmpeg uses
    h264_rkmpp as the default H.264 decoder.  -> use GStreamer + mppvideodec.
  * mppvideodec ! videoconvert ! BGR runs at ~1 fps (CPU reads the VPU's buffers); format=BGR fails
    (RGA_BLIT EINVAL).  -> take NV12 into OpenCV and call cv2.cvtColor.  width/height scaling works.
  * mppvideodec only outputs frames from MPEG-TS when h264parse gives whole access units (alignment=au).
  * GStreamer v4l2src asks rkisp for 2 buffers -> ~20 fps. v4l2-ctl uses 4 -> 30 fps, on kernel #31 and #32.
  * cv2.CAP_V4L2 on rkisp needs the single-planar kernel patch (#32); USB cameras work everywhere.
"""
import subprocess
from pathlib import Path

import cv2
import numpy as np

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".bmp"}
DEMUX = {".mp4": "qtdemux", ".mov": "qtdemux", ".m4v": "qtdemux", ".mkv": "matroskademux",
         ".ts": "tsdemux", ".h264": None, ".264": None}
H264 = "h264parse ! video/x-h264,alignment=au ! mppvideodec"


def parse_size(text):
    if not text:
        return None
    w, h = text.lower().split("x")
    return int(w), int(h)


def nv12_tail(size, live):
    scale = " width=%d height=%d" % size if size else ""
    sink = "appsink drop=true max-buffers=1 sync=false" if live else "appsink max-buffers=2 sync=false"
    return "%s%s ! video/x-raw,format=NV12 ! %s" % (H264, scale, sink)


class Reader:
    """Common interface: read() -> (ok, bgr); release(); .name; .live; .fps (nominal, may be 0)."""
    name, live, fps = "reader", False, 0.0

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.release()


class ImageReader(Reader):
    def __init__(self, path, repeat=1):
        self.img = cv2.imread(str(path))
        if self.img is None:
            raise IOError("cannot read image " + str(path))
        self.left, self.name = repeat, "image " + Path(path).name

    def read(self):
        if self.left <= 0:
            return False, None
        self.left -= 1
        return True, self.img.copy()

    def release(self):
        pass


class GstNV12Reader(Reader):
    """OpenCV CAP_GSTREAMER with an NV12 appsink; OpenCV 4.2 returns NV12 as one (h*3/2, w) plane.
    lazy=True (network streams): cv2.VideoCapture.open() blocks until the first data arrives, so the
    pipeline is opened on the first read(), inside the reader thread, not in the caller."""

    def __init__(self, pipeline, name, live, fps=0.0, lazy=False):
        self.pipeline, self.name, self.live, self.fps = pipeline, name, live, fps
        self.cap = None
        if not lazy:
            self._open()

    def _open(self):
        self.cap = cv2.VideoCapture(self.pipeline, cv2.CAP_GSTREAMER)
        if not self.cap.isOpened():
            raise IOError("GStreamer could not open: " + self.pipeline)

    def read(self):
        if self.cap is None:
            self._open()
        ok, raw = self.cap.read()
        if not ok or raw is None:
            return False, None
        if raw.ndim == 2:
            return True, cv2.cvtColor(raw, cv2.COLOR_YUV2BGR_NV12)
        return True, raw

    def release(self):
        if self.cap is not None:
            self.cap.release()


class PipeReader(Reader):
    """Raw frames from a child process' stdout (v4l2-ctl or ffmpeg)."""

    def __init__(self, cmd, w, h, fmt, name, live, fps=0.0):
        self.w, self.h, self.fmt = w, h, fmt
        self.frame_bytes = {"nv12": w * h * 3 // 2, "bgr24": w * h * 3}[fmt]
        self.name, self.live, self.fps = name, live, fps
        self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=0)
        self.buf = bytearray(self.frame_bytes)

    def read(self):
        view, got = memoryview(self.buf), 0
        while got < self.frame_bytes:
            n = self.proc.stdout.readinto(view[got:])
            if not n:
                return False, None
            got += n
        data = np.frombuffer(self.buf, np.uint8)
        if self.fmt == "nv12":
            return True, cv2.cvtColor(data.reshape(self.h * 3 // 2, self.w), cv2.COLOR_YUV2BGR_NV12)
        return True, data.reshape(self.h, self.w, 3).copy()

    def release(self):
        if self.proc.poll() is None:
            self.proc.terminate()
        try:
            self.proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
        self.proc.stdout.close()


class CvReader(Reader):
    def __init__(self, cap, name, live=True):
        if not cap.isOpened():
            raise IOError("cannot open " + name)
        self.cap, self.name, self.live = cap, name, live
        self.fps = cap.get(cv2.CAP_PROP_FPS) or 0.0

    def read(self):
        return self.cap.read()

    def release(self):
        self.cap.release()


def v4l2_driver(dev):
    out = subprocess.run(["v4l2-ctl", "-d", dev, "-D"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                         universal_newlines=True).stdout
    for line in out.splitlines():
        if "Driver name" in line:
            return line.split(":", 1)[1].strip()
    return ""


def open_camera(dev, size=None, backend="auto"):
    driver = v4l2_driver(dev)
    if driver.startswith("rkisp"):
        w, h = size or (1280, 960)              # the ISP scales 1632x1224 down for us
        if backend in ("auto", "v4l2ctl"):
            cmd = ["v4l2-ctl", "-d", dev, "--set-fmt-video=width=%d,height=%d,pixelformat=NV12" % (w, h),
                   "--stream-mmap=4", "--stream-count=0", "--stream-to=-"]
            return PipeReader(cmd, w, h, "nv12", "rkisp %s %dx%d via v4l2-ctl" % (dev, w, h), True, 30.0)
        if backend == "gst":
            pipe = ("v4l2src device=%s ! video/x-raw,format=NV12,width=%d,height=%d ! "
                    "appsink drop=true max-buffers=1 sync=false" % (dev, w, h))
            return GstNV12Reader(pipe, "rkisp %s %dx%d via GStreamer v4l2src" % (dev, w, h), True)
        if backend == "cv":                      # needs the single-planar kernel (#32)
            cap = cv2.VideoCapture(dev, cv2.CAP_V4L2)
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, w)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, h)
            return CvReader(cap, "rkisp %s via cv2.CAP_V4L2" % dev)
        raise ValueError("unknown camera backend " + backend)
    # USB (UVC) and anything else with a normal single-planar capture node
    w, h = size or (640, 480)
    cap = cv2.VideoCapture(dev, cv2.CAP_V4L2)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, w)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, h)
    return CvReader(cap, "%s %s via cv2.CAP_V4L2" % (driver or "camera", dev))


def open_source(spec, size=None, realtime=False, camera_backend="auto", decoder="mpp"):
    """size: (w, h) to scale in the decoder / ISP; realtime: play a file at its own pace and drop
    frames the detector cannot keep up with (behaves like a live stream)."""
    spec = str(spec)
    if spec.startswith("/dev/video"):
        return open_camera(spec, size, camera_backend)
    if spec.startswith("udp://"):
        port = int(spec.rsplit(":", 1)[1])
        pipe = ("udpsrc port=%d buffer-size=4194304 caps=\"video/mpegts,systemstream=(boolean)true\" ! "
                "tsdemux ! %s" % (port, nv12_tail(size, True)))
        return GstNV12Reader(pipe, "UDP MPEG-TS :%d" % port, True, lazy=True)
    if spec.startswith("rtsp://"):
        pipe = "rtspsrc location=%s latency=200 ! rtph264depay ! %s" % (spec, nv12_tail(size, True))
        return GstNV12Reader(pipe, "RTSP " + spec, True, lazy=True)
    if spec.startswith(("http://", "https://")):
        pipe = "souphttpsrc location=%s is-live=true ! tsdemux ! %s" % (spec, nv12_tail(size, True))
        return GstNV12Reader(pipe, "HTTP MPEG-TS " + spec, True, lazy=True)
    path = Path(spec)
    ext = path.suffix.lower()
    if ext in IMAGE_EXT:
        return ImageReader(path)
    if not path.exists():
        raise IOError("no such file: " + spec)
    probe = cv2.VideoCapture(str(path), cv2.CAP_FFMPEG)      # metadata only (fps, size)
    fps = probe.get(cv2.CAP_PROP_FPS) or 0.0
    w0, h0 = int(probe.get(cv2.CAP_PROP_FRAME_WIDTH)), int(probe.get(cv2.CAP_PROP_FRAME_HEIGHT))
    probe.release()
    if decoder == "ffmpeg":
        w, h = size or (w0, h0)
        cmd = ["ffmpeg", "-nostdin", "-v", "error"] + (["-re"] if realtime else []) + [
            "-c:v", "h264_rkmpp", "-i", str(path), "-an", "-vsync", "0", "-vf", "scale=%d:%d" % (w, h),
            "-f", "rawvideo", "-pix_fmt", "bgr24", "pipe:1"]
        return PipeReader(cmd, w, h, "bgr24", "file %s via ffmpeg h264_rkmpp" % path.name, realtime, fps)
    demux = DEMUX.get(ext, "qtdemux")
    src = "filesrc location=%s ! " % path + ("%s ! " % demux if demux else "")
    if realtime:   # appsink sync=true paces the file by its timestamps; drop keeps only the newest frame
        tail = nv12_tail(size, True).replace("sync=false", "sync=true")
    else:
        tail = nv12_tail(size, False)
    return GstNV12Reader(src + tail, "file %s via mppvideodec" % path.name, realtime, fps)
