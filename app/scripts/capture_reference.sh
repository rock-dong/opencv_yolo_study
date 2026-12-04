#!/bin/bash
# Board: capture the reference outputs shown on the lab pages (course maintenance, not a student step).
#   bash scripts/capture_reference.sh  -> results/reference/LNN_*.txt
cd "$(dirname "$0")/.."
R=results/reference
rm -rf "$R" && mkdir -p "$R"
clean() { grep -vE "cap_gstreamer|RgaBlit|rect\[|handl-fd|f-blend|patamaters|rga_api|size_with_stride|^\s*$"; }
run() { local f=$1; shift; { echo "\$ $*"; eval "$@" 2>&1 | clean; echo; } >> "$R/$f"; }

run L00_check_board.txt "bash scripts/check_board.sh"
run L01_image_basics.txt "python3 py/image_basics.py assets/bus.jpg --out results/l01"
run L02_video_bench.txt "python3 py/video_bench.py assets/test.mp4 | grep -E '^(file|cv-|gst-|ffmpeg-)'"
run L02_video_bench.txt "ffmpeg -hide_banner -nostdin -i assets/test.mp4 -frames:v 1 -f null - 2>&1 | grep -E 'h264_rkmpp|slow software'"
run L03_camera_check.txt "python3 py/camera_check.py"
run L03_camera_check.txt "strace -f -e trace=ioctl -o /tmp/gst.strace timeout 10 gst-launch-1.0 -q v4l2src device=/dev/video0 num-buffers=10 ! video/x-raw,format=NV12,width=1280,height=960 ! fakesink; grep -E 'REQBUFS.*count=[1-9]' /tmp/gst.strace | sed 's/^[0-9]* //'"
run L03_camera_check.txt "strace -f -e trace=ioctl -o /tmp/ctl.strace v4l2-ctl -d /dev/video0 --set-fmt-video=width=1280,height=960,pixelformat=NV12 --stream-mmap=4 --stream-count=10 --stream-to=/dev/null; grep -E 'REQBUFS.*count=[1-9]' /tmp/ctl.strace"
run L04_classify.txt "python3 py/classify.py assets/space_shuttle_224.jpg"
run L04_classify.txt "python3 py/classify.py assets/bus.jpg --runs 20"
for m in yolov8n_cut_rk3566_i8 yolov5s_relu_rk3566_i8 yolov5s_demo150_rk3566 resnet18_rk3566; do
    run L05_rknn_info.txt "./build/rknn_info models/$m.rknn 50"
done
for m in yolov5s yolov5s-demo yolov8n; do
    run L07_detect_bus.txt "python3 py/detect.py assets/bus.jpg --model $m --out results/l07/$m | grep -E '^(objects|npu_ms|post_ms)'"
done
for c in 0.25 0.5 0.75; do
    run L07_detect_bus.txt "python3 py/detect.py assets/bus.jpg --model yolov5s --conf $c --out results/l07/conf$c | grep -E '^objects'"
done
run L07_detect_bus.txt "python3 py/detect.py assets/bus.jpg --model yolov8n --classes person --out results/l07/person | grep -E '^objects'"
run L07_detect_bus.txt "cat results/l07/yolov8n/boxes.csv"
run L09_streams.txt "python3 py/detect.py assets/test.mp4 --size 1280x720 --workers 2 --record results/l09/movie.mp4 --out results/l09/movie"
run L09_streams.txt "ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,avg_frame_rate -of compact results/l09/movie.mp4"
run L09_streams.txt "bash scripts/loopback_stream.sh assets/test.mp4 5000 14 >/dev/null 2>&1 & sleep 4; timeout 20 python3 py/detect.py udp://:5000 --seconds 8 | grep -E '^(waiting|frames|first)'; wait"
run L09_streams.txt "bash scripts/loopback_stream.sh assets/test_live.mp4 5000 14 >/dev/null 2>&1 & sleep 4; timeout 20 python3 py/detect.py udp://:5000 --workers 2 --seconds 8 | grep -E '^(frames|first|throughput|latency)'; wait"
for w in 1 2 3; do
    run L10_camera.txt "python3 py/detect.py /dev/video0 --workers $w --seconds 8 | grep -E '^(source|frames|throughput|npu_ms|latency)'"
done
run L10_camera.txt "python3 py/detect.py /dev/video9 --workers 2 --seconds 8 | grep -E '^(source|frames|throughput|npu_ms|latency)'"
run L11_qt.txt "QT_QPA_PLATFORM=offscreen python3 py/qt_hello.py --screenshot results/l11/hello.png --quit-after 2.5"
run L11_qt.txt "QT_QPA_PLATFORM=offscreen python3 py/qt_yolo.py --source assets/test.mp4 --size 1280x720 --autostart --seconds 9 --screenshot results/l11/gui.png"
run L12_cpp.txt "rm -rf build/cpp && cmake -S cpp -B build/cpp | grep -E 'OpenCV|Configuring done' && cmake --build build/cpp -j4 | grep -E 'Built target'"
for m in yolov8n yolov5s; do
    run L12_cpp.txt "./build/yolo_cpp assets/bus.jpg --model $m"
done
for w in 1 2 3; do
    run L12_cpp.txt "./build/yolo_cpp assets/test.mp4 --size 1280x720 --workers $w | grep -E '^(frames|median)'"
done
run L12_cpp.txt "./build/yolo_cpp /dev/video0 --workers 2 --frames 300 | grep -E '^(source|frames|median)'"
run L12_cpp.txt "QT_QPA_PLATFORM=offscreen ./build/qt_yolo_cpp --source assets/test.mp4 --autostart --seconds 9 --screenshot results/l12/qt.png | grep 'frames shown'"
echo "reference outputs in $R"
