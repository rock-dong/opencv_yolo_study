# TEACHER_GUIDE — claude_lab (YOLO + OpenCV + RK3566 NPU + Qt on LubanCat-0W)

For a tutor agent or a human helper. Facts in section 3 were measured on this board on 2026-11-24; quote them, do not guess.
Lab pages are generated: edit `_generator/lNN.py` (or `lib.py`), run `python3 _generator/build.py` from this folder.
Expected outputs on the pages come from `samples/reference_outputs/*.txt` (board: `app/scripts/capture_reference.sh`; WSL: L06/L08 files).

## 1. Environment

| Item | Value |
|---|---|
| Board | EmbedFire LubanCat-Zero (LubanCat-0W), RK3566, 4× Cortex-A55, 4 GB RAM, `ssh cat@192.168.3.45` (passwordless sudo), serial COM4 @1500000 |
| OS / kernel | Ubuntu 20.04.6, 4.19.232. `#32` = single-planar rkisp patch (branch `ffmpeg-single-planar`), `#31` = vendor. Both supported; the board runs #32 (rollback command in AGENTS.md "Board state"). |
| Desktop | XFCE on HDMI-1 1920×1080, user `cat` logged in on tty7 (`:0`). ssh programs set `DISPLAY=:0` themselves. |
| Cameras | `/dev/video0` rkisp_mainpath (OV8858 via ISP, needs `rkaiq_3A.service`), `/dev/video9` EagleEye USB (uvcvideo: YUYV/MJPG/NV12) |
| Course app on board | `~/claude-lab/app` (deployed by `host/deploy.sh`; `results/` and `build/` survive redeploys). (The development copy `~/claude-lab/app.dev` was removed after the final rehearsal.) |
| WSL | Ubuntu 20.04, Python 3.8.10, venvs in `~/claude_lab_venvs/{rknn150,yolo_export,tools}` (+ `rknn152`, used only to show the v6 problem), work files `~/claude_lab_work/` |
| Network | WSL2 is behind Windows NAT: WSL → board works (ssh, UDP push); board → WSL does not. The student may have a Windows VPN on; ssh and UDP push were verified with it on. |

## 2. What this course changed on the board (2026-11-24, approved by the student)

- `sudo apt-get install -y python3-pyqt5 cmake qtbase5-dev libopencv-dev` — 66 packages, nothing removed, same OpenCV 4.2.0 / Qt 5.12.8 as before. Log: `/tmp/claude-lab-apt.log` (lost at reboot).
- `pip3 install --user rknn_toolkit_lite2-1.5.2-cp38-cp38-linux_aarch64.whl` (+ ruamel.yaml 0.18.16, ruamel.yaml.clib 0.2.8 compiled locally). NumPy stays 1.17.4.
- Nothing else: no kernel, driver, librknnrt, /boot or service changes. Undo commands are in L00 step 2.

## 3. Verified fact sheet

### Versions
- librknnrt `1.5.0 (e6fe0c678@2023-05-25T08:09:20)` in `/usr/lib`; RKNPU driver `v0.8.2` (`sudo cat /sys/kernel/debug/rknpu/version`); NPU = DRM `card1` (`fde40000.npu`), render node `renderD129`; devfreq 200–900 MHz, idle reading 600 MHz.
- NPU device tree source: `arch/arm64/boot/dts/rockchip/rk3568.dtsi` defines `rknpu: npu@fde40000`. The RK3566 includes this file via `rk3566.dtsi`. Linux names the device `fde40000.npu`.
- Python 3.8.10, OpenCV 4.2.0 (`python3-opencv 4.2.0+dfsg-5`, FFMPEG yes, GStreamer 1.16.2, V4L2, GTK 3.24, TBB), NumPy 1.17.4.
- GStreamer rockchipmpp: `mppvideodec`, `mpph264enc`, `mpph265enc`, `mppjpegenc/dec`; `rkximagesink`, `kmssink`; librga 2.2.0 (runtime prints `rga_api version 1.9.2_[1]`), MPP 1.5.0.
- FFmpeg 4.2.4-1ubuntu0.1 (Rockchip build) with `h264_rkmpp`, `hevc_rkmpp`, `vp8/vp9_rkmpp`; **default H.264 decoder is h264_rkmpp**. `libavcodec58` candidate 4.2.7 (stock) is NOT held → `apt upgrade` would replace it.
- `cv2.VideoCapture(file, CAP_FFMPEG)` on this image returns only 38–47 of 240 frames but reads the whole file (verified 2026-11-25): libavcodec's old `avcodec_decode_video2` wrapper cannot return every frame of a decoder like `h264_rkmpp` and logs `Some frames will be dropped` (FFmpeg 4.2.4 `decode.c:871-877`; visible after `av_log_set_level(32)` from `libavutil.so.56` via ctypes). `CAP_PROP_POS_MSEC` runs 0 → 9.7–9.97 s of the 10 s file, about 200 ms (5 frames) per `read()`. The count does not depend on the loop speed: `grab()` only 42, normal `read()` 41–47, `read()` + `sleep(0.2)` 46. `OPENCV_FFMPEG_CAPTURE_OPTIONS="video_codec;h264"` (software) returns 240/240. `libgstrockchipmpp.so` (mppvideodec) links `librockchip_mpp` and `librga`, not libavcodec. Who does what (verified 2026-11-25 for one `read()` loop of 30 frames): the MP4 has 240 packets for 240 frames (`ffprobe -count_packets`), so one packet = one AU and nothing splits the stream; the decoder declares the bitstream filter `h264_mp4toannexb` (`AVCodec.bsfs` of `h264_rkmpp`, read with ctypes) and libavcodec runs it; the wrapper creates no thread: `/proc/self/task` shows only the Python thread plus `mpp_dec_parser` and `mpp_dec_hal`, which MPP creates (`mpp_thread_create`); with `strace -f -e trace=ioctl,openat` the parser thread makes ~170 `/dev/mpp_service` ioctls (about one per decoded frame, = register write and start) and 54 `/dev/dri/card0` ioctls, the hal thread ~170 `/dev/mpp_service` ioctls (= wait for the VPU), and the Python thread 21 `/dev/mpp_service` and 174 `/dev/rga` ioctls (about one per decoded frame, so every frame is copied out, also the dropped ones). In MPP `mpp/codec/mpp_dec_normal.c` (develop, only a reference: the board has 1.5.0) the parser thread runs `mpp_parser_prepare`/`mpp_parser_parse`/`mpp_hal_reg_gen`/`mpp_hal_hw_start` and the hal thread `mpp_hal_hw_wait` and `mpp_dec_push_display`. strace trap: an `openat` line printed as `<unfinished ...>` has no fd number, so match the resumed line too, or the `/dev/rga` fd is lost. Figure: `l02d` in `_generator/l02.py` (a schematic cycle with no counts). Measured 2026-11-25 with an `LD_PRELOAD` shim on `avcodec_decode_video2` and `av_read_frame` (dlopen `libavcodec.so.58` / `libavformat.so.58` for `dlsym`; `RTLD_NEXT` segfaults because cv2 loads them privately): 241 decode calls (240 packets + the EOF flush) for 42 pictures, each picture after 5–7 calls; the calls with `got=0` take under 1 ms, the call with `got=1` takes 35–68 ms (it waits for MPP); `frame->pts` (offset 136) of the returned picture is 5–7 time-base ticks (about 5 frames) older than the packet pts just sent (offset 8), and consecutive returned pictures are about 5 frames apart, so the frames in between were decoded and discarded. `av_read_frame` was called ~700 times because test.mp4 also has an AAC audio stream (index 1), which OpenCV reads and skips. Likely mechanism, from mainline `rkmppdec.c` (the board's build is patched and differs; not read): `INPUT_MAX_PACKETS 4` and "make sure we keep decoder full" (`freeslots > 1` → `AVERROR(EAGAIN)` without fetching a frame), then a blocking fetch with `RECEIVE_FRAME_TIMEOUT 100` ms; with the old API `compat_decode` (`decode.c:816-895`) keeps the first frame of the loop and drops the next ones. The queue depth is the wrapper's setting, so the ratio may differ on other builds or boards; only this board and `test.mp4` were tested.
- Qt 5.12.8, PyQt5 5.14.1, gcc 9.4.0, CMake 3.16.3.

### RKNN model format (the key compatibility fact)
- Bytes 8–11 of a `.rknn` file = format version. librknnrt 1.5.0 accepts ≤ 4. Error for v6: `E RKNN: 6, 4` / `Invalid RKNN model version 6` / `RKNN_ERR_MODEL_INVALID` at `init_runtime` (load_rknn succeeds).
- rknn-toolkit2 1.5.0 → v4 (works). 1.5.2, 1.6.0, 2.3.2 → v6. The vendor 2026 AI archive's `dev_env/rknn_toolkit_lite2/examples/resnet18/*.rknn` are v6; its `dev_env/rknpu2/.../yolov5s-640-640.rknn` is v4; its `example/*` (yolov8, yolo11, …) target runtime 2.3.2.
- Toolkit 1.5.0 wheel: `rockchip-linux/rknn-toolkit2` tag v1.5.0, `packages/rknn_toolkit2-1.5.0+1fa95b5c-cp38-cp38-linux_x86_64.whl`, sha256 `f4af6ff0…651c4`. Lite2 1.5.2 (local tarball) runs v4 models fine on runtime 1.5.0.
- Lite2 is only the Python binding to librknnrt: its compiled `rknnlite/api/rknn_runtime.cpython-38-aarch64-linux-gnu.so` opens `/usr/lib/librknnrt.so` (`rknn_init`, `rknn_inputs_set`, `rknn_run`, `rknn_outputs_get`). `RKNNLite.load_rknn` only reads the file; `init_runtime` → `build_graph` hands it to the runtime; `inference` = set_inputs/run/get_outputs. Same method names as the PC `RKNN` class, without `load_onnx`/`build`/`export_rknn`.
- `rknn.load_onnx(outputs=[...])` (toolkit cutting the graph) segfaults on yolov8n with both 1.5.0 and 1.5.2 → cut with `onnx.utils.extract_model` (`host/cut_onnx.py`).
- Uncut yolov8n (1×84×8400): toolkit 1.5.0 prints `REGTASK: The bit width of field value exceeds the limit` but writes a file; on the board every run fails `failed to submit!, op name: Mul:/model.22/Mul_2`, ~6.4 s, kernel `RKNPU: job timeout` + `soft reset`, output constant 325.65. NPU recovers. File kept only in `host/models/`.
- Input size is fixed at export: `host/models/yolov5s_relu.onnx` and `yolov8n_cut.onnx` have input `[1, 3, 640, 640]`, so every frame is letterboxed to 640×640 (L01 figure). Square is the export choice, not an NPU rule: yolov8n exported at `imgsz=(384, 640)` converts for rk3566 with toolkit 1.5.0 (`build`/`export_rknn` return 0; not run on the board).

### Models in app/models (all v4, see SHA256SUMS)
| name in code | file | outputs | notes |
|---|---|---|---|
| yolov5s | yolov5s_relu_rk3566_i8.rknn | 3× (1,255,H,W) int8 zp −128 scale 1/255 | Rockchip ReLU export, **sigmoid inside the model** |
| yolov5s-demo | yolov5s_demo150_rk3566.rknn | 3× (1,255,H,W) zp 83/48/46 | vendor rknpu2 1.5.0 demo, **sigmoid not in model** |
| yolov8n | yolov8n_cut_rk3566_i8.rknn | 6: (1,64,H,W) box DFL + (1,80,H,W) cls logits per scale | ultralytics 8.4.218 export, opset 12, cut |
| — | resnet18_rk3566.rknn | (1,1000) | from rknn-toolkit2 GitHub v1.5.0 lite2 example |
Calibration: 20 COCO images from the AI archive (`host/calib/`). Config: mean 0, std 255, rk3566, `quantized_algorithm=normal`.

### NPU timing (rknn_info, 50 runs, zero input)
| model | NPU run (PERF_RUN) | set+run+get int8 | set+run+get float |
|---|---|---|---|
| yolov8n cut | 37–40 ms | 44–47 ms | 60–64 ms |
| yolov5s relu | 48.2–48.6 ms | 56–57 ms | 67–68 ms |
| yolov5s demo | 52.8–53.0 ms | 60.4–60.6 ms | 71.2–71.4 ms |
| resnet18 | 11.1–11.3 ms | 11.7 ms | 11.4–11.7 ms |
RKNNLite.inference (Python, float out): resnet18 15.3–15.9 ms; yolov8n ~52–60 ms (1 worker). RKNNLite releases the GIL (busy loop kept 90% speed next to inference).
librknnrt prints `W RKNN: Output(...): size_with_stride larger than model origin size ...` **to stdout** for every output on every run (outputs whose row stride is padded, e.g. 20×20); `RKNN_LOG_LEVEL` has no effect through lite2. `py/npu.py` filters exactly that line (`CLAB_RKNN_WARN=1` shows it).

### Detection results (bus.jpg 640×640, conf 0.25, IoU 0.45)
- yolov5s: person 0.88, 0.87, 0.84, bus 0.69, person 0.30. yolov5s-demo: 0.88, 0.87, 0.83, bus 0.70, 0.33. yolov8n: person 0.86 ×3, bus 0.86, person 0.31. C++ int8 decoders give the same scores.
- Decoder check (2026-11-24, `host/check_decoders.py`, float ONNX on WSL): `decode_v8` equals the full model's Detect head on all 8400 anchors (box ≤ 0.0001 px; class argmax differs only at scores ≤ 3.4e-6, float32 sigmoid ties) and the end-to-end result equals Ultralytics 8.4.218 (5 boxes, 0.00 px). yolov5s_relu outputs are in 0..0.999 (sigmoid inside). Board int8 vs float: same objects, boxes within ~2 px.
- C++ `RknnYolo` refuses models whose tensors do not match its decoder (input NHWC 1×S×S×3; outputs int8 NCHW, 3×255 for v5, 64/80 pairs for v8) and turns failed `rknn_*` calls into errors; a worker error stops `Pipeline` (`error()`). `--conf` must be strictly between 0 and 1 (Python and C++).
- conf 0.5 drops the 0.30 person; conf 0.75 drops the bus.
- Wrong `sigmoid_in_model` for yolov5s → dozens of boxes at 0.37–0.52 and 62 s post-processing (25,200 candidates into Python NMS).
- test.mp4 frame 4: rocks detected as "sheep" 0.56–0.59 (false positives); cartoon bird 0.76.

### Video decode (test.mp4: 1920×1080 H.264 Constrained Baseline, 240 frames, 24 fps, tbr 30; only 3 IDR frames)
| method | frames | fps | CPU |
|---|---|---|---|
| cv2 CAP_FFMPEG | 38–47 / 240 | 12–13 | 60% |
| mppvideodec ! videoconvert ! BGR (no longer in L02) | (30) | 1.1 | 101% |
| mppvideodec → NV12 appsink → cvtColor | 240 | 23.4 | 150% |
| … width=1280 height=720 | 240 | 54.5 | 158% |
| … width=640 height=360 | 240 | 140–146 | 168% |
| ffmpeg pipe h264_rkmpp, -vsync 0, bgr24 | 240 | 26–28 | 112–117% |
| ffmpeg pipe software 4 threads | 240 | 29–30 | 271–283% |
- `mppvideodec format=BGR` (format=16): RGA fails every frame (`RgaBlit RGA_BLIT fail: Invalid argument`, `rect[0, 0, 1920, 1080, 5760, 1080, 1792, 0]`; kernel `rga_mm: Only get buffer 6221824 byte ... required 18662400 byte`). **Froze the board once** (section 5). Never run it.
- RGA NV12→BGR itself works (2026-11-26, librga 1.9.2, C++ `imcvtcolor`, 1080p): output within 1 level of `cv2.cvtColor`. Time per frame: virtual address (malloc) 22.6 ms, `cv2.cvtColor` 8.0 ms, **dma-buf 4.9 ms** (720p: 9.7 / 4.4 / 2.8 ms). dma-buf came from a DRM dumb buffer on `/dev/dri/card0` (`DRM_IOCTL_MODE_CREATE_DUMB` + `drmPrimeHandleToFD`), then `wrapbuffer_fd`. No `/dev/dma_heap` or `/dev/ion` on this kernel. Shown as a tip box in L02 Step 3. That MPP hands its DMA buffer fd to RGA is our reading (kernel messages name `dma_buf_ptr`); not traced.
- `mpph264enc` with BGR appsrc: `Internal data stream error`. NV12/I420 work (`videoconvert` first).
- yolov8n post-processing on `assets/bus.jpg` (2026-11-27, board, `py/yolo.py`, conf 0.25, IoU 0.45): 6 outputs, 1,209,600 values; 8,400 cells → 40 above threshold → 5 detections after NMS (bus 0.86, person 0.86 ×3, person 0.31). `postprocess()` (decode + NMS, float32 input) takes 8.4 ms median of 50. `bus.jpg` on the board is 640×640, so the boxes are the same before and after unletterbox. Shown in the L05 Background figure.
- MPEG-TS input needs `h264parse ! video/x-h264,alignment=au ! mppvideodec`; with alignment=nal no frame comes out.
- ffmpeg rawvideo output without `-vsync 0` duplicates frames (300+ instead of 240).
- OpenCV 4.2 returns an NV12 appsink frame as a (h·1.5, w) single-channel Mat. Checked on test.mp4 (1080p, no scaling): `(1620, 1920)` uint8, 3,110,400 bytes; `m[:1080]` = Y, `m[1080:].reshape(540, 960, 2)` = U,V pairs; `COLOR_YUV2BGR_NV12` gives `(1080, 1920, 3)`.
- `ffprobe … key_frame` marks all 240 frames of test.mp4 as key frames; NAL counting shows 3 IDR (type 5). `assets/test_live.mp4` (made on WSL: x264 veryfast main, 1280×720, `-g 24 -keyint_min 24 -sc_threshold 0`, 3 Mbit/s, `-vsync 0`) has 10 IDR in 240 frames.

### Cameras
| reader | API | kernels | fps | first frame |
|---|---|---|---|---|
| v4l2-ctl `--stream-mmap=4 --stream-to=-` pipe, NV12 | MPLANE, REQBUFS 4 | #31 + #32 | 29.9–30.0 | ~260 ms |
| GStreamer v4l2src | MPLANE NM12, REQBUFS **2** | #31 + #32 | 19.8–20.2 | ~400 ms |
| cv2 CAP_V4L2 | single-planar | **#32 only** | 29.7–30.0 | ~270 ms |
| USB /dev/video9 CAP_V4L2 640×480 | single-planar | both | 30.0 | ~200 ms |
GStreamer `framerate=30/1`, `io-mode=dmabuf`, more appsink buffers: all still ~20 fps (buffer count is the cause). First OV8858 frames are dark/tinted (3A warm-up).

### Live pipeline numbers (yolov8n, 2026-11-24)
| case | Python | C++ |
|---|---|---|
| MP4 → 1280×720, workers 1/2/3 | 14.6 / 17.3–17.7 / 18.3 fps | 18.7–18.8 / 21.7–22.2 / 23.0–23.4 fps |
| OV8858 1280×960, workers 1/2/3 | 11.9 / 15.1–15.3 / 15.8 fps; latency 139 / 183 / 236 ms | 2 workers: 20.5–20.7 fps, 138 ms |
| USB 640×480, 2 workers | 17.6 fps, 159 ms | — |
| UDP push from WSL (test_live.mp4), 2 workers | 16.4 fps, first frame 0.65 s, 152 ms | — |
| UDP loopback test_live / test.mp4 late join | first frame 0.68 s / 3.18 s | — |
| PyQt5 GUI offscreen (realtime MP4) | 13.3–13.4 fps | Qt C++ GUI: 20.3–21.0 fps |
- `--udp-out`: 10 s → 1461 datagrams × 1316 bytes (mpegtsmux alignment=7).
- Recording: 240-frame 1280×720 24 fps H.264 MP4 from the file; live recordings written at 15 fps.
- Once (1 of ~10 runs) the C++ 2-worker MP4 run read only 233/240 frames (early EOS); not reproduced in 6 later runs.

### Qt
- `DISPLAY=:0` works from ssh (cat owns the session, `~/.Xauthority`). `libGL error: failed to load driver: rockchip` is harmless. Offscreen: `QT_QPA_PLATFORM=offscreen` + `grab().save()`.

## 4. Per-lab notes
- L00: setup_venvs.sh downloads ~1.5 GB (torch CPU); rknn150 pins numpy 1.19.5/onnx 1.10/onnxruntime 1.10 (no torch/TF: ONNX only).
- L01: OpenCV 4.2 checks behind the step 1 API table: `imwrite` returns False for a missing folder, raises `cv2.error` for `.xyz`; a gray PNG re-read with the default flag is 3-channel; `GaussianBlur` (4, 4) and `countNonZero` on BGR raise `cv2.error`; Canny(60, 140) on bus.jpg gray = 34715 edge pixels with the 5×5 blur, 68132 without; `putText("中")` draws the same as "???"; `getTextSize("bus?", SIMPLEX, 1.0, 2)` = 75×22, baseline 10. Canny (100, 200) = 25082 edge pixels (592 → 408 chains), a strict subset of (60, 140); kept by thirds top/middle/bottom 70/81/66%; median L1 gradient lost 104 vs kept 226. The portrait variant's edges.png is identical (Canny reads gray from img).
- L02: step 4 snippet prints `(1080, 1280) -> (720, 1280, 3)`. Step 1 explains the 6 result lines as 6 ways in 3 types (A `cv-ffmpeg`; B the three `gst-mpp-nv12*` lines; C the two `ffmpeg-pipe-*` lines); the Background figure draws 4 paths (the 3 NV12 sizes as one, no `ffmpeg-pipe-sw`, plus the never-run `format=BGR`). Board checks behind the step 1 tables: both ffmpeg pipe ways convert yuv420p → bgr24 with swscale on the CPU ("No accelerated colorspace conversion"); `np.frombuffer` on the pipe bytes is read-only (assignment raises ValueError, but OpenCV 4.2 `cv2.rectangle` still draws into it, even into the `bytes` object), so `sources.py` adds `.copy()`; `RUSAGE_CHILDREN` counts the ffmpeg child only after `p.wait()` (0.00 s before, 5.28 s after, in a test); `--only` takes several names and still prints the `file says` line; `--limit N` caps the frames and fps then includes the open time (10 frames = 36 fps); the `gst-mpp-videoconvert` way (capped at 30 frames, 1.1 fps) was removed from `video_bench.py` and L02 on 2026-11-25 because YOLO never uses it; its numbers stay in the table below as a fact. `video_bench.py` builds `… ! qtdemux ! h264parse ! h264parse ! video/x-h264,alignment=au ! mppvideodec …` (`gst()` and `dec` both add `h264parse`; harmless, left as is).
- L03: on kernel #31 the `cv` row fails to open; expected.
- L06: toolkit 1.5.0 conversion of yolov5s_relu prints 4 dtype warnings only (1.5.2 also printed Resize→Deconvolution warnings).
- L08: re-exporting yolov8n.onnx changes metadata bytes but the converted .rknn stays byte-identical (sha f9683ae2…).
- L09: start receivers before senders when using test.mp4; test_live.mp4 allows late joins. Pushing results to Windows needs VLC + a firewall rule (not verified end-to-end). A background `ffmpeg` (`… &`) in an interactive ssh/serial shell is stopped by the TTY and sends no packet (the receiver prints `first frame never arrived`): `loopback_stream.sh` uses `-nostdin` and step 3 adds `</dev/null`; re-run `host/deploy.sh` so the board has the fixed script.
- L11/L12: only one program may use a camera at a time.

## 5. Incidents and errata
- **2026-11-24 board freeze**: the decode benchmark's `mppvideodec format=BGR` case made RGA fail on every frame; the kernel printed several `rga_mm`/`rga_job` errors per frame to the 1.5 Mbaud serial console and the board stopped answering (ssh and serial). Power cycle fixed it; the case was removed from `py/video_bench.py`, and every capture path now releases on failure. After any new GStreamer/RGA pipeline check `dmesg | grep -c rga_mm`.
- A long-running ssh session can drop with `client_loop: send disconnect: Broken pipe` when the board is overloaded; re-check with `ping`.
- Never stop board processes with `pkill -f <pattern>` from an ssh command line: the pattern also matches that ssh session's own shell. Use `kill <pid>`.

## 6. Troubleshooting
| symptom | cause | fix |
|---|---|---|
| `Invalid RKNN model version 6` | model from toolkit ≥ 1.5.2 | rebuild with rknn150 venv (L06) |
| `init_runtime failed`, dmesg `RKNPU: job timeout` | model needs unsupported op sizes (e.g. uncut yolov8) | cut the tail (L08) |
| OpenCV file read returns only ~1 frame in 5 (38–47 of 240) | CAP_FFMPEG + h264_rkmpp: old decode API drops frames | use GStreamer mppvideodec (py/sources.py) |
| 1 fps decode | videoconvert on VPU buffers | NV12 appsink + cv2.cvtColor |
| UDP stream: no frames | sender started first with test.mp4 / alignment=nal / port | start receiver first, use test_live.mp4, keep `alignment=au` |
| camera `Device or resource busy` | another reader | `fuser -v /dev/video0` |
| OV8858 dark/green | rkaiq_3A not running or first frames | `systemctl is-active rkaiq_3A.service`; wait 1–2 s |
| `cv` camera backend cannot open | kernel #31 | use default v4l2ctl backend |
| Qt window does not appear from ssh | DISPLAY | scripts set `:0`; desktop must be logged in |
| too many `W RKNN ... size_with_stride` lines | lite2 warning on stdout | harmless; py/npu.py filters it |
| C++ `error: ... v8 decoder needs 6 outputs` / `must be int8 NCHW` | file in `models/` does not match the zoo entry (wrong cut, float model) | rebuild it (L06/L08) or fix `model_zoo()` |
