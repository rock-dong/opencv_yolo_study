"""Reproduce the L02 frame loss using the benchmark's OpenCV read loop."""

import argparse
from pathlib import Path

import cv2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path, nargs="?", default=Path("assets/test.mp4"))
    video = parser.parse_args().video
    if not video.is_file():
        parser.error(f"video file missing: {video}")

    cap = cv2.VideoCapture(str(video), cv2.CAP_FFMPEG)
    try:
        if not cap.isOpened():
            parser.exit(1, "Could not open the video with OpenCV CAP_FFMPEG.\n")

        expected = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        count, shape = 0, None
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            count += 1
            shape = frame.shape
    finally:
        cap.release()

    print(f"OpenCV {cv2.__version__} CAP_FFMPEG default  {count}/{expected} frames  shape={shape}")
    print(f"Attempt {count + 1}: cap.read() returned False")


if __name__ == "__main__":
    main()
