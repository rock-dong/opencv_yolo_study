"""L02: compare ways to decode an H.264 MP4 into BGR frames for OpenCV on the RK3566.

  python3 py/video_bench.py assets/test.mp4            # all methods
  python3 py/video_bench.py assets/test.mp4 --only gst-mpp-nv12 ffmpeg-pipe-rkmpp
GStreamer prints a few warnings on stderr; add 2>/dev/null.
Reports frames read, frames/s and CPU seconds (this process + children) for each method.
"""
import argparse
import resource
import subprocess
import time

import cv2
import numpy as np


def gst(src, tail):
    return "filesrc location=%s ! qtdemux ! h264parse ! %s ! appsink sync=false max-buffers=2" % (src, tail)


def nv12(cap):
    """Wrap a GStreamer capture whose appsink gives NV12 and convert each frame on the CPU."""
    class Conv:
        def isOpened(self):
            return cap.isOpened()

        def read(self):
            ok, f = cap.read()
            return (ok, cv2.cvtColor(f, cv2.COLOR_YUV2BGR_NV12)) if ok else (False, None)

        def release(self):
            cap.release()
    return Conv()


def methods(src, w, h):
    dec = "h264parse ! video/x-h264,alignment=au ! mppvideodec"
    g = lambda tail: cv2.VideoCapture(gst(src, tail), cv2.CAP_GSTREAMER)
    return {
        # 1 OpenCV's own FFmpeg backend: on this image libavcodec's default H.264 decoder is h264_rkmpp
        "cv-ffmpeg": lambda: cv2.VideoCapture(src, cv2.CAP_FFMPEG),
        # 2 (not run) "mppvideodec format=BGR": the plugin's RGA conversion fails on every frame here
        #   (RGA_BLIT EINVAL, kernel "rga_mm: Only get buffer 6221824 byte ... required 18662400 byte").
        #   The kernel error flood on the 1.5 Mbaud serial console froze the board once. Do not use it.
        # 3 VPU decode -> NV12 into OpenCV -> cv2.cvtColor
        "gst-mpp-nv12": lambda: nv12(g(dec + " ! video/x-raw,format=NV12")),
        # 4 same, the decoder scales with RGA first
        "gst-mpp-nv12-1280x720": lambda: nv12(g(dec + " width=1280 height=720 ! video/x-raw,format=NV12")),
        "gst-mpp-nv12-640x360": lambda: nv12(g(dec + " width=640 height=360 ! video/x-raw,format=NV12")),
        # 5 the ffmpeg program through a pipe; -vsync 0 = one output frame per decoded frame
        "ffmpeg-pipe-rkmpp": lambda: PipeReader(["-c:v", "h264_rkmpp", "-i", src], w, h),
        "ffmpeg-pipe-sw": lambda: PipeReader(["-threads", "4", "-c:v", "h264", "-i", src], w, h),
    }


class PipeReader:
    """Minimal cv2.VideoCapture look-alike over `ffmpeg ... -f rawvideo -pix_fmt bgr24 pipe:1`."""

    def __init__(self, input_args, w, h):
        self.w, self.h = w, h
        self.p = subprocess.Popen(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error"] + input_args +
                                  ["-an", "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "bgr24", "pipe:1"],
                                  stdout=subprocess.PIPE)

    def isOpened(self):
        return self.p.poll() is None

    def read(self):
        n = self.w * self.h * 3
        buf = self.p.stdout.read(n)
        if len(buf) != n:
            return False, None
        return True, np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 3)

    def getBackendName(self):
        return "ffmpeg-pipe"

    def release(self):
        self.p.stdout.close()
        self.p.wait()


def cpu_seconds():
    me = resource.getrusage(resource.RUSAGE_SELF)
    kids = resource.getrusage(resource.RUSAGE_CHILDREN)
    return me.ru_utime + me.ru_stime + kids.ru_utime + kids.ru_stime


def run(name, make, limit):
    c0, t0 = cpu_seconds(), time.perf_counter()
    cap = make()
    if not cap.isOpened():
        cap.release()
        return "%-22s could not open" % name
    n, shape = 0, None
    while not limit or n < limit:
        ok, frame = cap.read()
        if not ok:
            break
        n += 1
        shape = frame.shape
    cap.release()
    dt, cpu = time.perf_counter() - t0, cpu_seconds() - c0
    return "%-22s frames=%4d  shape=%-15s  %6.1f fps  cpu=%5.1f s (%3.0f%% of one core)" % (
        name, n, shape, n / dt if dt else 0, cpu, 100 * cpu / dt if dt else 0)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("video")
    p.add_argument("--only", nargs="*")
    p.add_argument("--limit", type=int, default=0)
    a = p.parse_args()
    probe = cv2.VideoCapture(a.video, cv2.CAP_FFMPEG)
    w, h = int(probe.get(cv2.CAP_PROP_FRAME_WIDTH)), int(probe.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print("file says: %dx%d, %.2f fps, %d frames" % (w, h, probe.get(cv2.CAP_PROP_FPS),
                                                     probe.get(cv2.CAP_PROP_FRAME_COUNT)))
    probe.release()
    for name, make in methods(a.video, w, h).items():
        if a.only and name not in a.only:
            continue
        print(run(name, make, a.limit), flush=True)


if __name__ == "__main__":
    main()
