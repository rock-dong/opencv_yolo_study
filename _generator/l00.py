from lib import *


# Board layers in the colour-blind friendly style (LAYER and layer_tag in svg.py).
def _layer(f, x, y, w, h, title, lines, kind):
    stroke, fill, tc, lc = LAYER[kind][:4]
    f.box(x, y, w, h, title, lines, stroke, fill, sw=3, tcolor=tc, lcolor=lc)
    layer_tag(f, x + w - 10 - tag_width(kind), y + 9, kind)


def _legend(f, x, y):
    for kind in ('app', 'lib', 'kernel', 'hw'):
        stroke, fill = LAYER[kind][:2]
        f.rect(x, y - 10, 28, 20, stroke, fill, 4, 3)
        x += 36
        x += layer_tag(f, x, y - 9.5, kind) + 6
        f.text(x, y + 4.5, LAYER[kind][5], 12.5, INK)
        x += tw(LAYER[kind][5], 12.5) + 24
    f.legend(x, y, [('arrow', 'call', 'file or call'), ('arrow', 'bad', 'rejected')], gap=22)


def figure():
    f = Fig('l00', 524, 'What runs where: the version chain from the PC to the NPU',
            'WSL on the PC has three Python environments: yolo_export makes yolov8n.onnx (1), rknn150 with rknn-toolkit2 1.5.0 '
            'converts it to an RKNN format v4 file, and host/deploy.sh copies it to the board (2). On the board your program calls '
            'librknnrt 1.5.0 (3), which submits jobs to the RKNPU 0.8.2 kernel driver (4), which runs the NPU (5). Files from '
            'rknn-toolkit2 1.5.2 or newer are format v6 and are rejected by the runtime.')
    f.panel(10, 10, 400, 470, 'WSL on the PC', 'x86_64 · Ubuntu 20.04 · ~/claude_lab_venvs', WSL)
    f.box(26, 72, 368, 80, 'yolo_export venv', ['ultralytics 8.4.218 + torch (CPU)', 'yolov8n.pt → yolov8n.onnx (L08)'], WSL)
    f.arrow([(210, 152), (210, 196)], 'call', n=1, at=(186, 174), label='.onnx', lpos=(224, 179), lanchor='start')
    f.box(26, 196, 368, 80, 'rknn150 venv · rknn-toolkit2 1.5.0',
          ['.onnx → INT8 quantization → .rknn (L06)', 'writes RKNN format v4  ✓'], WSL)
    f.box(26, 304, 368, 60, 'tools venv', ['static ffmpeg: push a test stream (L09)'], WSL)
    f.box(26, 396, 368, 60, 'rknn-toolkit2 1.5.2 / 1.6.0 / 2.3.2', ['write RKNN format v6  ✗'], VERM, LIGHT[VERM], dash='6 4')

    f.panel(590, 10, 400, 470, 'LubanCat-0W board', 'RK3566 · aarch64 · Ubuntu 20.04 · kernel 4.19.232', BOARD)
    _layer(f, 606, 72, 368, 80, 'your program', ['Python: RKNNLite (rknn_toolkit_lite2 1.5.2)', 'C / C++: rknn_api.h, link librknnrt'], 'app')
    f.arrow([(790, 152), (790, 196)], 'call', n=3, at=(766, 174), label='load model, run', lpos=(804, 179), lanchor='start')
    _layer(f, 606, 196, 368, 76, 'librknnrt.so 1.5.0 · /usr/lib', ['user-space runtime', 'loads RKNN format v4 or lower'], 'lib')
    f.arrow([(790, 272), (790, 316)], 'call', n=4, at=(766, 294), label='submit job (ioctl)', lpos=(804, 299), lanchor='start')
    _layer(f, 606, 316, 368, 60, 'RKNPU driver 0.8.2 · kernel', ['DRM device /dev/dri/card1'], 'kernel')
    f.arrow([(790, 376), (790, 410)], 'hw', n=5, at=(766, 393), label='run the graph', lpos=(804, 398), lanchor='start')
    _layer(f, 606, 410, 368, 56, 'NPU hardware · fde40000.npu', ['INT8 · one core · 200–900 MHz'], 'hw')

    f.arrow([(394, 236), (492, 236), (492, 112), (606, 112)], 'call', n=2, at=(492, 174))
    f.text(549, 100, 'host/deploy.sh', 12, BLUE, 700, 'middle', halo=True)
    f.text(549, 132, 'tar over ssh', 12, BLUE, 700, 'middle', halo=True)
    f.arrow([(394, 426), (566, 426), (566, 234), (606, 234)], 'bad')
    for i, s in enumerate(['✗ init_runtime:', 'Invalid RKNN', 'model version 6']):
        f.text(493, 318 + i * 17, s, 12, VERM, 700, 'middle', halo=True)
    _legend(f, 14, 508)
    return f.html()


FIGURE = figure()

LAB = dict(
    num=0, file='L00_setup.html', title='Setup: what runs where, and which versions must match',
    zh='环境准备：PC 与开发板的分工、版本匹配、安装与部署',
    goal=P('Prepare both machines and understand the <b>version chain</b> 版本链 that decides whether a model runs on the NPU at all: '
           'the toolkit on the PC writes an <code>.rknn</code> file whose format version must be one the board runtime accepts. '
           'At the end the course app is on the board, the C/C++ programs are built there, and one script prints every fact the labs rely on.'),
    outline=['Two machines: WSL converts models, the board runs them',
             'The version chain: rknn-toolkit2 → .rknn format → librknnrt → rknpu driver',
             'What this course installed on the board (and how to remove it)',
             'Three Python environments on WSL, no sudo',
             'Deploy <code>app/</code>, check the board, build the C and C++ programs'],
    background=(
        BOX('note', 'How Linux finds the NPU',
            P('When the board starts, Linux reads the <b>device tree</b> 设备树, a description of the hardware on the board. '
              'Each hardware entry is called a <b>node</b> 节点. The NPU node is <code>npu@fde40000</code>. The part after <code>@</code> gives its hardware address. '
              'Linux names the device <code>fde40000.npu</code>, as shown in the HW box below.')
            + P('The RKNPU driver uses <b>DRM</b>, a Linux interface 接口 that gives programs access to the device. '
                'On this board, the driver gives the NPU the device file 设备文件 <code>/dev/dri/card1</code>. '
                'The <code>librknnrt</code> library uses this interface to send work to the driver.')),
        READ('Follow one model from the PC to the NPU: the numbers 1 to 5 are the order. '
             'Each board box has a tag and its own brightness: APP = your program (light blue), LIB = library (yellow), '
             'KERNEL = kernel driver (black), HW = hardware (grey).'),
        FIGURE,
        BOX('note', 'What is an <code>.rknn</code> file?',
            P('It is the model in the form the NPU runs. rknn-toolkit2 on the PC reads a trained model (here <code>.onnx</code>), '
              'quantizes it to INT8, compiles it for one chip (<code>target_platform="rk3566"</code>) and saves everything in one binary file. '
              'The board only loads and runs it: you cannot train or edit an <code>.rknn</code> file. To change the model, change the '
              '<code>.onnx</code> and convert again (L06, L08).')
            + UL(['<b>Header</b>: bytes 0–3 are <code>RKNN</code>, bytes 8–11 are the format version. All four course models start with '
                  '<code>52 4b 4e 4e 00 00 00 00 04 00 00 00</code> = "RKNN" … v4.',
                  '<b>Compiled graph</b>: the network layers, already turned into work for the RK3566 NPU.',
                  '<b>Weights</b>: stored as INT8 after quantization, so the file is small: '
                  '<code>yolov8n_cut_rk3566_i8.rknn</code> is 3.4 MB.',
                  '<b>Input and output tensors</b>: name, shape, layout and type (input <code>1×640×640×3 NHWC INT8</code>), '
                  'plus a zero point and scale per tensor to turn INT8 back into real numbers (L05 prints them).',
                  '<b>Preprocessing</b>: the mean/std chosen at conversion is built in, so the app passes raw uint8 RGB pixels (L06).'])),
        TABLE(['Piece', 'Where', 'Version here', 'Rule that matters'],
              [['RKNPU driver', 'kernel 4.19.232', '0.8.2', 'comes with the kernel; not changed by this course'],
               ['librknnrt.so', '<code>/usr/lib</code> on the board', '1.5.0 (e6fe0c678)', 'loads RKNN <b>format v4</b> or lower ("6, 4" in its error)'],
               ['rknn_toolkit_lite2', 'board, <code>pip --user</code>', '1.5.2', 'Python wrapper only; it calls the board\'s librknnrt 1.5.0'],
               ['rknn-toolkit2', 'WSL venv <code>rknn150</code>', '1.5.0', 'writes format v4 → runs here'],
               ['rknn-toolkit2 1.5.2 / 1.6.0 / 2.3.2', 'local archives', '—', 'write format v6 → <code>Invalid RKNN model version 6</code> on this board'],
               ['vendor yolov8 / yolo11 / yolo26 examples', '2026 AI archive <code>example/</code>', 'runtime 2.3.2', 'need a newer librknnrt; not used (we keep 1.5.0)']]),
        P('That last row is why the course converts its own models with toolkit 1.5.0 (L06, L08) instead of copying the newest vendor models.'),
        BOX('note', 'What is <code>rknn_toolkit_lite2</code>, the "lite" Python package on the board?',
            P('Despite "toolkit" in its name, it converts nothing. It is the Python binding 绑定层 to the board\'s librknnrt, which is a C library. '
              'Its main part is a compiled module, <code>rknnlite/api/rknn_runtime.cpython-38-aarch64-linux-gnu.so</code>, that opens '
              '<code>/usr/lib/librknnrt.so</code> and calls its C API, the same API the C/C++ programs use.')
            + TABLE(['RKNNLite method (Python)', 'What happens'],
                    [['<code>load_rknn(path)</code>', 'Python only: reads the file bytes into memory; nothing is checked yet'],
                     ['<code>init_runtime()</code>', 'librknnrt <code>rknn_init</code> parses and checks the model; a format v6 file fails here'],
                     ['<code>inference(inputs=[img])</code>', 'NumPy → <code>rknn_inputs_set</code> → <code>rknn_run</code> on the NPU → <code>rknn_outputs_get</code> → NumPy']])
            + UL(['"lite" = the PC rknn-toolkit2 Python API with only the run part kept: the same <code>load_rknn</code>, <code>init_runtime</code>, '
                  '<code>inference</code>, but no <code>load_onnx</code>, <code>build</code> or <code>export_rknn</code>. Python code moves from WSL to the board with small changes.',
                  'C/C++ programs (L05 <code>rknn_info</code>, L12 <code>yolo_cpp</code>) do not need it: they call librknnrt directly.',
                  'Its own version (1.5.2) does not decide what runs; librknnrt 1.5.0 and the model\'s format version do (next box).'])),
        BOX('tip', 'Why the model file matters more than the Python wheel',
            P('The lite2 wheel is <code>cp38 … linux_aarch64</code> and the board runs Python 3.8.10, so it installs and imports. '
              'But lite2 is only a wrapper: every run prints <code>librknnrt version: 1.5.0</code>, the board\'s own runtime (number 3 in the figure). '
              'The real check happens when that runtime loads the model: the file\'s format version must be v4 or lower.')
            + UL(['The rule is about the toolkit that <b>wrote</b> the model (1.5.0 → v4), not the wheel that <b>runs</b> it.',
                  'A newer toolkit or a vendor 2026 model fails at <code>init_runtime</code>, not at <code>pip install</code> — easy to miss.',
                  '<code>py/npu.py</code> reads the version (bytes 8–11 of the file) before loading and tells you to rebuild with 1.5.0.'])),
        KEYWORDS(['<b>venv</b>: a separate Python environment with its own packages; three on WSL, so torch, toolkit 1.5.0 and ffmpeg do not clash.',
                  '<b>wheel</b> (<code>.whl</code>): a pip package file; <code>cp38 … aarch64</code> = for CPython 3.8 on 64-bit ARM.',
                  '<b>runtime</b> (librknnrt): the user-space library that loads an <code>.rknn</code> file and drives the NPU; Python and C/C++ both use it.',
                  '<b><code>.rknn</code> file</b>: a model already quantized and compiled for the RK3566 NPU by rknn-toolkit2 (see the box under the figure).',
                  '<b>RKNN format version</b>: a number in the <code>.rknn</code> file header; runtime 1.5.0 loads v4 or lower.',
                  '<b>DRM device</b>: the NPU driver registers like a GPU (<code>/dev/dri/card1</code>); the runtime talks to it with ioctl calls.'])),
    steps=(
        STEP(1, 'WSL: create the three Python environments (once)',
             P('Everything lives in <code>~/claude_lab_venvs</code>; <code>virtualenv</code> comes from <code>pip --user</code>, so no sudo is needed. '
               'The rknn-toolkit2 1.5.0 wheel comes from Rockchip\'s GitHub (tag v1.5.0) and is checked by SHA-256. About 1.5 GB is downloaded (torch CPU is the big part).'),
             CMD('wsl', '''cd /mnt/d/RockChip/opencv_study/claude_lab
bash host/setup_venvs.sh'''),
             OUT('''W __init__: rknn-toolkit2 version: 1.5.0+1fa95b5c
torch 2.4.1+cpu ultralytics 8.4.218
ffmpeg version 4.2.2-static https://johnvansickle.com/ffmpeg/  Copyright (c) 2000-2019 the FFmpeg developers''',
                 'Expected output (last lines)')),
        STEP(2, 'Board: the packages this course added',
             P('On this board they are <b>already installed</b> (2026-11-24). For another board, or after re-flashing, run:'),
             CMD('board', '''sudo apt-get install -y python3-pyqt5 cmake qtbase5-dev libopencv-dev
pip3 install --user pkgs/rknn_toolkit_lite2-1.5.2-cp38-cp38-linux_aarch64.whl
python3 -c "import numpy, cv2; from rknnlite.api import RKNNLite; print(numpy.__version__, cv2.__version__, 'RKNNLite OK')"'''),
             OUT('''1.17.4 4.2.0 RKNNLite OK'''),
             TABLE(['Added', 'Why', 'Undo'],
                   [['apt: <code>python3-pyqt5</code>', 'Qt GUI in Python (L11)', '<code>sudo apt remove python3-pyqt5</code>'],
                    ['apt: <code>cmake qtbase5-dev libopencv-dev</code>', 'build the C++ apps on the board (L12)', '<code>sudo apt remove cmake qtbase5-dev libopencv-dev &amp;&amp; sudo apt autoremove</code>'],
                    ['pip --user: <code>rknn_toolkit_lite2 1.5.2</code> (+ ruamel.yaml)', 'Python NPU API (L04 on)', '<code>pip3 uninstall rknn-toolkit-lite2 ruamel.yaml ruamel.yaml.clib</code>']]),
             P('The apt dry run showed 66 new packages, nothing removed, and the same OpenCV 4.2.0 / Qt 5.12.8 that the board already ran. '
               'Pip compiled <code>ruamel.yaml.clib</code> (a few minutes) and left NumPy at 1.17.4, which matters: the board\'s <code>python3-opencv</code> was built against it.')),
        STEP(3, 'WSL: deploy the app to the board',
             CMD('wsl', '''cd /mnt/d/RockChip/opencv_study/claude_lab
bash host/deploy.sh            # tar over ssh to ~/claude-lab/app, then checks the model checksums'''),
             OUT('''models/resnet18_rk3566.rknn: OK
models/yolov5s_demo150_rk3566.rknn: OK
models/yolov5s_relu_rk3566_i8.rknn: OK
models/yolov8n_cut_rk3566_i8.rknn: OK''')),
        STEP(4, 'Board: print every fact the labs depend on',
             CMD('board', '''cd ~/claude-lab/app
bash scripts/check_board.sh'''),
             REF('L00_check_board.txt', 'check_board'),
             P('Compare with the table above. Two lines decide later labs: <code>default H.264 decoder ... h264_rkmpp</code> (L02) and '
               '<code>Device Caps</code> of <code>/dev/video0</code>: with the patched kernel <code>#32</code> it lists both <i>Video Capture</i> and '
               '<i>Video Capture Multiplanar</i>; the stock kernel <code>#31</code> lists only the multiplanar one (L03).')),
        STEP(5, 'Board: build the C and C++ programs (native, about 1 minute)',
             CMD('board', '''cd ~/claude-lab/app
make -C c                                   # -> build/rknn_info      (L05)
cmake -S cpp -B build/cpp && cmake --build build/cpp -j4   # -> build/yolo_cpp, build/qt_yolo_cpp (L12)
ls build'''),
             OUT('''cpp  qt_yolo_cpp  rknn_info  yolo_cpp'''))),
    tips=['<b>On the board, do not run a blind <code>sudo apt upgrade</code></b> (this applies to the LubanCat only, not to WSL2): '
          'on the board, <code>apt-cache policy libavcodec58</code> shows Installed <code>7:4.2.4-1ubuntu0.1</code> '
          '(Rockchip build with <code>h264_rkmpp</code>) and Candidate <code>7:4.2.7-0ubuntu0.1</code> (stock Ubuntu). Kernel and X server packages are on hold; FFmpeg is not, '
          'so an upgrade would replace the Rockchip FFmpeg. WSL2 has no Rockchip FFmpeg, so <code>apt upgrade</code> there is fine.',
          'The camera labs work on both kernels: <code>#31</code> (vendor) and <code>#32</code> (our single-planar patch). Check with <code>uname -v</code>.',
          'Keep <code>rkaiq_3A.service</code> running: without it the OV8858 image stays dark and green-tinted.',
          'The board address is <code>192.168.3.45</code> here; if it changes, pass it to <code>host/deploy.sh</code> and <code>host/push_stream.sh</code>.',
          'A VPN on Windows can change how WSL reaches the board. ssh worked with it on; check UDP streams (L09) again if you switch it.',
          '<code>host/deploy.sh</code> keeps <code>results/</code> and <code>build/</code> on the board, so redeploying does not lose your runs.'],
    questions=[
        ('The board prints <code>Invalid RKNN model version 6</code>. Which piece is wrong?',
         P('The model file. It was written by rknn-toolkit2 1.5.2 or newer (format v6); librknnrt 1.5.0 reads v4 at most. '
           'Rebuild it with toolkit 1.5.0, or upgrade the board runtime (not done in this course).')),
        ('Why is the Python package on the board called <i>lite</i>?',
         P('It can only load an existing <code>.rknn</code> and run it. Conversion, quantization and simulation are in the full rknn-toolkit2, which only exists for x86_64.')),
        ('Why must NumPy stay at 1.17.4 on the board?',
         P('<code>python3-opencv</code> 4.2 from Ubuntu was compiled against that NumPy ABI. A pip upgrade of NumPy can break <code>import cv2</code>.')),
        ('Where is the NPU in the device tree / DRM?',
         P('The device tree node is <code>npu@fde40000</code>, and its Linux device name is <code>fde40000.npu</code>. '
           'The RKNPU driver exposes it as <code>/dev/dri/card1</code> (render node <code>renderD129</code>). Display is <code>card0</code>.'))],
    interview=[
        ('A customer converted a model with the newest toolkit and it fails on an older board image. What do you check first?',
         P('The runtime version on the board (<code>strings /usr/lib/librknnrt.so | grep version</code> or the <code>I RKNN</code> log line), the model\'s toolkit version '
           '(also printed in the <code>RKNN Model Information</code> line, or bytes 8–11 of the file), and the error text. Fix by converting with a toolkit that matches the runtime, '
           'or by upgrading the user-space runtime together with a compatible driver.')),
        ('Why convert on a PC at all instead of on the board?',
         P('Conversion needs the full framework stack (ONNX, quantization calibration, graph optimizer for the NPU) and is only shipped for x86_64. The board only needs the small runtime.'))],
    files=['<code>host/setup_venvs.sh</code> · <code>host/deploy.sh</code> · <code>app/scripts/check_board.sh</code>',
           '<code>app/pkgs/rknn_toolkit_lite2-1.5.2-cp38-cp38-linux_aarch64.whl</code> (from the local rknn-toolkit2-1.5.2 tarball)'],
    done=['<code>setup_venvs.sh</code> prints the three versions',
          '<code>check_board.sh</code> on the board matches the reference output (models v4, checksums OK)',
          '<code>build/</code> contains <code>rknn_info</code>, <code>yolo_cpp</code> and <code>qt_yolo_cpp</code>',
          'You can explain the version chain in one sentence'],
)
