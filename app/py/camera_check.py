"""L03: find the cameras and measure every way of reading them.

  python3 py/camera_check.py                     # list devices, test all backends, 60 frames each
  python3 py/camera_check.py --dev /dev/video0 --backend v4l2ctl --size 1280x960 --snap results/l03/ov8858.jpg
"""
import argparse
import subprocess
import time

import cv2

from sources import open_camera, parse_size, v4l2_driver


def list_cameras():
    """Capture nodes that matter: rkisp main path (first node of 'rkisp_mainpath') and UVC cameras."""
    out = subprocess.run(["v4l2-ctl", "--list-devices"], stdout=subprocess.PIPE, universal_newlines=True).stdout
    cams, title = [], None
    for line in out.splitlines():
        if line and not line.startswith(("\t", " ")):
            title = line.strip()
        elif line.strip().startswith("/dev/video") and title:
            if "rkisp_mainpath" in title or "usb" in title.lower():
                cams.append((line.strip(), title))
                title = None                     # first node of each device only
    return cams


def measure(dev, backend, size, frames, snap=None):
    t0 = time.perf_counter()
    try:
        cam = open_camera(dev, size, backend)
    except Exception as e:  # noqa: BLE001 - report and continue with the next backend
        return "%-12s %-8s could not open: %s" % (dev, backend, e)
    ok, frame = cam.read()
    first = (time.perf_counter() - t0) * 1000
    if not ok:
        cam.release()
        return "%-12s %-8s opened but no frame (wrong kernel for this backend?)" % (dev, backend)
    t1, n = time.perf_counter(), 0
    while n < frames:
        ok, frame = cam.read()
        if not ok:
            break
        n += 1
    fps = n / (time.perf_counter() - t1)
    cam.release()
    time.sleep(0.5)
    if snap:
        cv2.imwrite(snap, frame)
    return "%-12s %-8s %-48s first frame %5.0f ms  %5.1f fps  %s  mean brightness %.0f" % (
        dev, backend, cam.name, first, fps, frame.shape, frame.mean())


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dev")
    p.add_argument("--backend", choices=["auto", "v4l2ctl", "gst", "cv"])
    p.add_argument("--size")
    p.add_argument("--frames", type=int, default=60)
    p.add_argument("--snap", help="save the last frame here")
    a = p.parse_args()
    cams = [(a.dev, v4l2_driver(a.dev))] if a.dev else list_cameras()
    for dev, title in cams:
        print("camera %s  (%s, driver %s)" % (dev, title, v4l2_driver(dev)))
    for dev, _ in cams:
        rkisp = v4l2_driver(dev).startswith("rkisp")
        backends = [a.backend] if a.backend else (["v4l2ctl", "gst", "cv"] if rkisp else ["auto"])
        for b in backends:
            print(measure(dev, b, parse_size(a.size), a.frames, a.snap), flush=True)


if __name__ == "__main__":
    main()
