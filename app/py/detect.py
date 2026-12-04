"""YOLO detection on any source (photo, MP4, live UDP/RTSP/HTTP stream, OV8858 or USB camera).

Examples (run in ~/claude-lab/app on the board):
  python3 py/detect.py assets/bus.jpg --out results/bus
  python3 py/detect.py assets/test.mp4 --model yolov5s --out results/movie --record results/movie/annotated.mp4
  python3 py/detect.py udp://:5000 --size 1280x720 --show                     # PC pushes the stream (L09)
  DISPLAY=:0 python3 py/detect.py /dev/video0 --show --workers 2              # OV8858 on the HDMI desktop
Keys in the window: q / Esc quit, space pause.
"""
import argparse
import csv
import os
import time
from pathlib import Path

import cv2

from common import FpsMeter, Stats, draw_detections, draw_hud, load_labels, probability
from pipeline import Pipeline
from sources import ImageReader, open_source, parse_size
from yolo import ZOO, Detector

LABELS = load_labels()


def gst_writer(target, fps, size):
    """H.264 on the VPU. mpph264enc fails on BGR input here (same RGA problem as the decoder),
    so videoconvert turns OpenCV's BGR into NV12 first. target: file.mp4 or udp://host:port."""
    if target.startswith("udp://"):
        host, port = target[6:].rsplit(":", 1)
        sink = "mpegtsmux alignment=7 ! udpsink host=%s port=%s sync=false" % (host, port)
    else:
        sink = "mp4mux ! filesink location=%s" % target
    pipe = "appsrc ! videoconvert ! video/x-raw,format=NV12 ! mpph264enc ! h264parse ! %s" % sink
    w = cv2.VideoWriter(pipe, cv2.CAP_GSTREAMER, 0, fps, size, True)
    if not w.isOpened():
        raise IOError("could not open writer: " + pipe)
    return w


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("source")
    p.add_argument("--model", default="yolov8n", choices=sorted(ZOO))
    p.add_argument("--conf", type=probability, default=0.25)
    p.add_argument("--iou", type=float, default=0.45)
    p.add_argument("--classes", help="comma separated names, e.g. person,car")
    p.add_argument("--size", help="decode / camera size WxH, e.g. 1280x720 (scaled by VPU/ISP)")
    p.add_argument("--realtime", action="store_true", help="play a file at its own speed, drop late frames")
    p.add_argument("--camera-backend", default="auto", choices=["auto", "v4l2ctl", "gst", "cv"])
    p.add_argument("--decoder", default="mpp", choices=["mpp", "ffmpeg"])
    p.add_argument("--workers", type=int, default=1, help="NPU worker threads (each has its own context)")
    p.add_argument("--max-frames", type=int, default=0)
    p.add_argument("--seconds", type=float, default=0)
    p.add_argument("--show", action="store_true", help="window on the board desktop (DISPLAY=:0)")
    p.add_argument("--fullscreen", action="store_true")
    p.add_argument("--record", help="annotated H.264 MP4 (hardware encoder)")
    p.add_argument("--record-fps", type=float, help="frame rate written into the MP4 (default: the file's own "
                   "rate; 15 for live sources, about what the detector delivers)")
    p.add_argument("--udp-out", help="send annotated H.264 MPEG-TS to host:port")
    p.add_argument("--out", help="folder for first.jpg, last.jpg, frames.csv, boxes.csv, summary.txt")
    a = p.parse_args()

    classes = None
    if a.classes:
        classes = {LABELS.index(c.strip()) for c in a.classes.split(",")}
    if a.show and not os.environ.get("DISPLAY"):
        os.environ["DISPLAY"] = ":0"            # the XFCE session on the HDMI monitor
    out = Path(a.out) if a.out else None
    if out:
        out.mkdir(parents=True, exist_ok=True)

    reader = open_source(a.source, parse_size(a.size), a.realtime, a.camera_backend, a.decoder)
    pipe = Pipeline(reader, lambda: Detector(a.model, a.conf, a.iou, classes), a.workers, a.max_frames)
    print("source: %s | model: %s (%s) | workers: %d" % (reader.name, a.model, ZOO[a.model]["file"], a.workers),
          flush=True)

    stats, meter = Stats(), FpsMeter()
    writers, frames_csv, boxes_csv = [], None, None
    if out:
        frames_csv = csv.writer(open(str(out / "frames.csv"), "w", newline=""))
        frames_csv.writerow(["frame", "read_ms", "prep_ms", "npu_ms", "post_ms", "latency_ms", "objects"])
        boxes_csv = csv.writer(open(str(out / "boxes.csv"), "w", newline=""))
        boxes_csv.writerow(["frame", "label", "score", "x1", "y1", "x2", "y2"])
    if a.show:
        cv2.namedWindow("claude-lab", cv2.WINDOW_NORMAL)
        if a.fullscreen:
            cv2.setWindowProperty("claude-lab", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

    n, t_start, last, paused = 0, time.perf_counter(), None, False
    t_frame = t_said = t_start
    t_first = t_last = None
    try:
        for r in pipe.results():
            now = time.perf_counter()
            if a.seconds and now - t_start >= a.seconds:
                break
            if r is None:                       # nothing new for 0.5 s
                if now - t_frame > 3 and now - t_said > 3:
                    print("waiting for frames from %s ... (stream running? see L09 'join a live stream')"
                          % reader.name, flush=True)
                    t_said = now
                continue
            t_frame = t_last = now
            t_first = t_first or now
            n += 1
            frame, dets = r["frame"], r["dets"]
            fps = meter.tick()
            for k in ("read_ms", "prep_ms", "npu_ms", "post_ms", "latency_ms"):
                stats.add(k, r[k])
            draw_detections(frame, dets, LABELS)
            draw_hud(frame, ["%s  %.1f fps" % (a.model, fps) if fps else a.model,
                             "npu %.0f ms  latency %.0f ms" % (r["npu_ms"], r["latency_ms"])])
            if frames_csv:
                frames_csv.writerow([n] + ["%.2f" % r[k] for k in
                                           ("read_ms", "prep_ms", "npu_ms", "post_ms", "latency_ms")] + [len(dets)])
                for x1, y1, x2, y2, s, c in dets:
                    boxes_csv.writerow([n, LABELS[int(c)], "%.3f" % s, int(x1), int(y1), int(x2), int(y2)])
                if n == 1:
                    cv2.imwrite(str(out / "first.jpg"), frame)
            if (a.record or a.udp_out) and not writers:
                size = (frame.shape[1], frame.shape[0])
                rate = a.record_fps or (15 if reader.live else (reader.fps if 0 < reader.fps <= 60 else 25))
                writers = [gst_writer(t, rate, size) for t in (a.record, a.udp_out and "udp://" + a.udp_out) if t]
            for w in writers:
                w.write(frame)
            if a.show:
                if not paused:
                    cv2.imshow("claude-lab", frame)
                key = cv2.waitKey(1) & 0xFF
                if key in (ord("q"), 27):
                    break
                if key == ord(" "):
                    paused = not paused
            last = frame
    except KeyboardInterrupt:
        pass
    finally:
        if a.show and last is not None and isinstance(reader, ImageReader):
            cv2.imshow("claude-lab", last)
            print("photo shown, press any key in the window to quit", flush=True)
            cv2.waitKey(0)
        pipe.close()
        for w in writers:
            w.release()
    if pipe.error:
        print("source error:", pipe.error)
    span = (t_last - t_first) if n > 1 else 0
    summary = ["source      %s" % reader.name, "model       %s" % a.model,
               "frames      %d processed, %d read, %d dropped (live sources keep the newest frame)" % (
                   n, pipe.read_count, pipe.dropped),
               "first frame %.2f s after start" % (t_first - t_start) if t_first else "first frame never arrived",
               "throughput  %.1f frames/s (first to last frame, %.1f s)" % ((n - 1) / span if span else 0, span),
               stats.summary(skip=min(5, max(0, n - 1)))]
    if last is not None and out:
        cv2.imwrite(str(out / "last.jpg"), last)
    if n == 1 and last is not None:
        print("objects:", ", ".join("%s %.2f" % (LABELS[int(d[5])], d[4]) for d in dets) or "none")
    text = "\n".join(summary)
    print(text)
    if out:
        (out / "summary.txt").write_text(text + "\n")


if __name__ == "__main__":
    main()
