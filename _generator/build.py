"""Build the claude_lab pages: python3 _generator/build.py   (run from claude_lab/)"""
import html as _h
import importlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib  # noqa: E402
from lib import E  # noqa: E402

OUT = os.path.dirname(HERE)
mods = sorted(m[:-3] for m in os.listdir(HERE) if m.startswith('l') and m[1:3].isdigit() and m.endswith('.py'))
labs = [importlib.import_module(m).LAB for m in mods]
lib.LABS[:] = [(L['num'], L['file'], L['title']) for L in labs]
open(f'{OUT}/course.css', 'w', encoding='utf-8').write(lib.CSS)
for L in labs:
    open(f'{OUT}/{L["file"]}', 'w', encoding='utf-8').write(lib.page(L))

TOPICS = {
    0: 'version chain · venvs · board packages · deploy', 1: 'ndarray · BGR/RGB · resize · letterbox',
    2: 'VPU decode · NV12 · GStreamer vs FFmpeg · 2 traps', 3: 'rkisp vs UVC · MPLANE · buffer count · 3A warm-up',
    4: 'RKNNLite · top-5 · timing · model format v4/v6', 5: 'C API · tensor attrs · int8 zp/scale · want_float',
    6: 'rknn-toolkit2 1.5.0 · calibration · mean/std', 7: 'anchors · sigmoid in/out of model · conf · NMS',
    8: 'ultralytics export · cut the tail · DFL', 9: 'record (mpph264enc) · UDP push from PC · IDR/GOP · latency',
    10: 'threads · workers · throughput vs latency · HDMI', 11: 'PyQt5 · signals/slots · QThread · QImage',
    12: 'CMake on board · int8 decode · Qt Widgets C++', 13: 'rehearsal · live demo · review · interview'}
cards = ''.join(
    f'<a class="card" href="{L["file"]}"><div class="n">LAB {L["num"]:02d}</div><h3>{E(L["title"])}</h3>'
    f'<p>{E(L["zh"])}</p><p style="margin-top:6px"><b>Topics:</b> {TOPICS[L["num"]]}</p></a>' for L in labs)

index = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Claude YOLO labs · RK3566 LubanCat-0W</title><link rel="stylesheet" href="course.css"></head><body>
<header class="top"><div class="wrap"><div class="kicker">Claude YOLO labs · course map</div>
<h1>YOLO, OpenCV and the RK3566 NPU — on this board, with this SDK</h1>
<div class="sub">LubanCat-0W · OV8858 + USB camera · Ubuntu 20.04 · OpenCV 4.2 · librknnrt 1.5.0 · MPP/RGA · Qt 5.12 · 从图片到实时检测</div>
</div></header><main><div class="wrap">
<section><h2>What you will be able to do 学习目标</h2><ul>
<li>Run YOLOv5s and YOLOv8n on the NPU on photos, MP4 files, a live stream pushed from the PC, the OV8858 camera and a USB camera — in Python and in C++.</li>
<li>Convert your own ONNX model for this board (the right toolkit version, calibration, cutting the head) and write its decoder.</li>
<li>Use OpenCV with the board's hardware: VPU decode/encode through GStreamer, ISP camera frames, and know the traps.</li>
<li>Build a Qt GUI (PyQt5 and C++ Widgets) that shows live detections on the HDMI desktop.</li>
</ul></section>
<section><h2>How to use this course 使用方法</h2><ul>
<li>Do the labs in order. Each page: goal → outline → just-enough background → hands-on steps with the <b>output captured on this board</b> → tips → questions → interview corner → done-when.</li>
<li>Labels: <span class="lbl wsl">WSL</span> type in WSL on the PC · <span class="lbl board">BOARD</span> ssh or serial, in <code>~/claude-lab/app</code> ·
<span class="lbl desk">BOARD DESKTOP</span> opens a window on the HDMI screen (from ssh the scripts set <code>DISPLAY=:0</code>) · <span class="lbl out">OUTPUT</span> what you should see.</li>
<li>All code is in <code>app/</code> (copied to the board by <code>host/deploy.sh</code>); PC-side tools in <code>host/</code>. Nothing in the kernel, NPU driver or NPU runtime is changed.</li>
<li>Stuck, or your output differs? Ask your teacher agent; it reads <a href="TEACHER_GUIDE.md">TEACHER_GUIDE.md</a> (verified facts and known traps).</li>
</ul></section>
<section><h2>Versions that decide everything 版本</h2>
<table><tr><th>Board (LubanCat-0W, RK3566)</th><th>PC (WSL Ubuntu 20.04, Python 3.8)</th></tr>
<tr><td>kernel 4.19.232 (#31 vendor or #32 single-planar patch) · RKNPU driver 0.8.2 · <b>librknnrt 1.5.0</b> · rknn_toolkit_lite2 1.5.2 · Python 3.8.10 ·
OpenCV 4.2.0 (FFmpeg, GStreamer 1.16.2, V4L2, GTK) · NumPy 1.17.4 · gstreamer1.0-rockchip (mppvideodec, mpph264enc) · FFmpeg 4.2.4 with h264_rkmpp ·
Qt 5.12.8 + PyQt5 5.14.1 · gcc 9.4 · CMake 3.16</td>
<td><b>rknn-toolkit2 1.5.0</b> (venv <code>rknn150</code>, writes RKNN format v4) · ultralytics 8.4 + torch 2.4.1 CPU (venv <code>yolo_export</code>) ·
static ffmpeg 4.2.2 (venv <code>tools</code>). Toolkit 1.5.2 / 1.6.0 / 2.3.2 from the local archives write format v6, which this board rejects.</td></tr></table></section>
<section><h2>Learning path 学习路线</h2>
<pre class="diag">
 L00 setup ─► L01 images ─► L02 video decode ─► L03 cameras ─► L04 NPU (Python) ─► L05 NPU (C API)
                                                                                         │
 L13 demo + review ◄─ L12 C++ + Qt ◄─ L11 Qt (PyQt5) ◄─ L10 live camera ◄─ L09 files + streams ◄─ L08 YOLOv8 ◄─ L07 YOLOv5 ◄─ L06 convert
</pre></section>
<section><h2>Labs</h2><div class="grid">{cards}</div></section>
<section><h2>Measured on this board (summary) 实测</h2>
<table><tr><th>What</th><th>Python</th><th>C++</th></tr>
<tr><td>YOLOv8n NPU run (PERF_RUN, int8 640×640)</td><td colspan="2">37–40 ms (YOLOv5s 48 ms, ResNet18 11 ms)</td></tr>
<tr><td>1080p H.264 MP4 decoded to 1280×720, YOLOv8n, 2 workers</td><td>17.3–17.7 fps</td><td>21.9–22.2 fps</td></tr>
<tr><td>OV8858 1280×960, YOLOv8n, 2 workers (fps / median latency)</td><td>15.1 fps / 183 ms</td><td>20.7 fps / 139 ms</td></tr>
<tr><td>UDP MPEG-TS stream (720p), 2 workers</td><td>16.4 fps (pushed from the PC) – 17.0 fps (loopback) / ~155 ms</td><td>—</td></tr></table></section>
<section><h2>Files 文件</h2><ul class="files">
<li><code>app/py/</code> Python: <code>detect.py</code> (any source), <code>sources.py</code>, <code>pipeline.py</code>, <code>yolo.py</code>, <code>npu.py</code>, <code>common.py</code>, lab scripts, <code>qt_hello.py</code>, <code>qt_yolo.py</code></li>
<li><code>app/c/rknn_info.c</code> (C API tour) · <code>app/cpp/</code> (CMake: <code>yolo_cpp</code>, <code>qt_yolo_cpp</code>) · <code>app/include/rknn_api.h</code> (rknpu2 1.5.0)</li>
<li><code>app/models/</code> four RKNN v4 models + <code>SHA256SUMS</code> · <code>app/assets/</code> photos, <code>test.mp4</code> (vendor), <code>test_live.mp4</code> (GOP 24), labels</li>
<li><code>app/scripts/</code> <code>check_board.sh</code>, <code>loopback_stream.sh</code>, <code>rehearse.sh</code>, <code>capture_reference.sh</code> · <code>app/pkgs/</code> lite2 1.5.2 wheel</li>
<li><code>host/</code> (WSL) <code>setup_venvs.sh</code>, <code>build_models.sh</code>, <code>convert.py</code>, <code>cut_onnx.py</code>, <code>deploy.sh</code>, <code>push_stream.sh</code>, <code>calib/</code>, <code>models/</code></li>
<li><code>samples/reference_outputs/</code> the captured outputs shown on the pages · <code>samples/board_cmds/</code> every command of every lab as a shell file · <code>samples/images/</code></li>
<li><code>TEACHER_GUIDE.md</code> verified facts, traps, incidents · <code>AGENTS.md</code> rules for agents · <code>my_notes/</code> yours</li>
</ul></section>
</div></main></body></html>'''
open(f'{OUT}/index.html', 'w', encoding='utf-8').write(index)

os.makedirs(f'{OUT}/samples/board_cmds', exist_ok=True)
for L in labs:
    page_html = open(f'{OUT}/{L["file"]}', encoding='utf-8').read()
    blocks = re.findall(r'<span class="lbl (board|wsl|desk)">[^<]*</span><pre class="cmd">(.*?)</pre>', page_html, flags=re.S)
    for kind in ('board', 'wsl'):
        cmds = [_h.unescape(t) for k, t in blocks if k == kind or (kind == 'board' and k == 'desk')]
        if not cmds:
            continue
        fn = f'{OUT}/samples/board_cmds/L{L["num"]:02d}_{kind}.sh'
        with open(fn, 'w', encoding='utf-8', newline='\n') as f:
            f.write(f'#!/bin/bash\n# L{L["num"]:02d} {L["title"]} -- {kind.upper()} commands, in page order.\n'
                    f'# Copy-paste block by block; read the lab page for what each block means.\n')
            for i, c in enumerate(cmds, 1):
                f.write(f'\n# ---- block {i} ----\n{c}\n')
print('wrote', len(labs), 'labs + index to', OUT)
for w in lib.WARNINGS:
    print('figure text too wide:', w)
