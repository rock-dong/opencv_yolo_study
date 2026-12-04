from lib import *


def figure():
    f = Fig('l12', 470, 'The C++ track: two programs, three headers, the board libraries',
            'CMakeLists.txt builds two programs on the board: yolo_cpp (command line) and qt_yolo_cpp (Qt Widgets, with AUTOMOC). '
            'Both include pipeline.hpp, which uses rknn_yolo.hpp (the RknnYolo class: letterbox, inputs_set, run, outputs_get in int8, '
            'decode, NMS) and sources.hpp (image, GStreamer, pipe and OpenCV camera sources). They link librknnrt 1.5.0, OpenCV 4.2, '
            'Qt 5.12.8 Widgets and Threads, all from the board itself; gcc 9.4 and CMake 3.16 compile them natively.')
    f.box(14, 30, 190, 104, 'CMakeLists.txt', ['cmake -S cpp -B build/cpp', 'cmake --build build/cpp', '→ app/build/'], SLATE,
          mono=True, lmono=True, lsize=11.5)
    f.arrow([(204, 70), (250, 70)], 'call')
    f.box(250, 30, 300, 76, 'yolo_cpp', ['src/yolo_cpp.cpp', 'command line, like py/detect.py'], BLUE, mono=True)
    f.arrow([(204, 44), (226, 44), (226, 16), (620, 16), (620, 30)], 'call')
    f.box(600, 30, 386, 76, 'qt_yolo_cpp', ['src/qt_yolo_cpp.cpp · Qt Widgets window', 'AUTOMOC → #include "qt_yolo_cpp.moc"'], BLUE,
          mono=True)
    f.arrow([(400, 106), (400, 150), (470, 150), (470, 166)], 'thin')
    f.arrow([(760, 106), (760, 150), (560, 150), (560, 166)], 'thin')
    f.text(515, 143, '#include', 11.5, MUTED, 400, 'middle', mono=True, halo=True)
    f.box(330, 166, 340, 64, 'pipeline.hpp', ['reader thread + N workers (one RknnYolo each)', 'in-order next(r, timeout)'], PURPLE,
          mono=True, center=True)
    f.arrow([(430, 230), (430, 250), (300, 250), (300, 268)], 'thin')
    f.arrow([(570, 230), (570, 250), (700, 250), (700, 268)], 'thin')
    f.box(100, 268, 400, 76, 'rknn_yolo.hpp  ·  class RknnYolo', ['letterbox → inputs_set → run → outputs_get (int8)',
                                                                  '→ decode v5 / v8 → NMS → unletterbox'], PURPLE, mono=True)
    f.box(530, 268, 400, 76, 'sources.hpp', ['ImageSource · GstSource (NV12 appsink)', 'PipeSource (v4l2-ctl) · CvSource (USB)'],
          PURPLE, mono=True)
    libs = [(40, 'librknnrt 1.5.0', 'find_library(rknnrt)'), (270, 'OpenCV 4.2', 'find_package · GStreamer inside'),
            (500, 'Qt 5.12.8 Widgets', 'find_package · optional'), (730, 'Threads', 'std::thread')]
    for x, t, ln in libs:
        f.box(x, 380, 220, 54, t, [ln], SLATE, LIGHT[SLATE], center=True, tsize=13, lsize=11.5)
    f.arrow([(200, 344), (200, 362), (150, 362), (150, 380)], 'hw')
    f.arrow([(400, 344), (400, 380)], 'hw')
    f.arrow([(640, 344), (640, 356), (420, 356), (420, 380)], 'hw')
    f.arrow([(986, 68), (996, 68), (996, 370), (610, 370), (610, 380)], 'hw', r=4)
    f.text(14, 460, 'Dashed arrows: links against a board library. Native build: gcc 9.4 and CMake 3.16 on the board itself.', 12.5,
           INK, 700)
    return f.html()


FIGURE = figure()


LAB = dict(
    num=12, file='L12_cpp.html', title='The C++ track: OpenCV C++, RKNN C API, Qt Widgets, CMake on the board',
    zh='C++ 路线：OpenCV C++ + RKNN C API + Qt，在板上用 CMake 编译',
    goal=P('Build the product-style version of the detector natively on the board: one header-only core (int8 YOLO decoders, sources, threaded pipeline), '
           'a command-line app and a Qt Widgets app. Compare it with the Python version on the same inputs and explain the difference.'),
    outline=['Native build with CMake: OpenCV 4.2, Qt 5.12, librknnrt 1.5.0 from the board',
             '<code>rknn_yolo.hpp</code>: letterbox, <code>want_float=0</code>, int8 thresholds, DFL and anchor decoders, NMS',
             '<code>sources.hpp</code> and <code>pipeline.hpp</code>: same design as the Python files',
             '<code>yolo_cpp</code> on photo, file and camera; numbers vs Python',
             '<code>qt_yolo_cpp</code>: QThread subclass, signals with QImage, AUTOMOC'],
    background=(
        READ('Top to bottom: the two programs, the headers they share, and the board libraries they link. Each header has a Python twin from the earlier labs.'),
        FIGURE,
        TABLE(['Python (L04–L11)', 'C++ (this lab)', 'What it does'],
              [['<code>py/npu.py</code> + <code>py/yolo.py</code>', '<code>rknn_yolo.hpp</code>', 'load the model, letterbox, NPU run, decode, NMS'],
               ['<code>py/sources.py</code>', '<code>sources.hpp</code>', 'photo, MP4 / UDP via GStreamer, camera pipe, USB camera'],
               ['<code>py/pipeline.py</code>', '<code>pipeline.hpp</code>', 'reader thread + workers + results in frame order'],
               ['<code>py/detect.py</code>', '<code>yolo_cpp.cpp</code>', 'command-line tool'],
               ['<code>py/qt_yolo.py</code>', '<code>qt_yolo_cpp.cpp</code>', 'Qt window']]),
        BOX('tip', 'Why build on the board and not cross-compile?',
            P('The board already has gcc 9.4, CMake 3.16 and the exact OpenCV/Qt/RKNN libraries the program will run with, '
              'so there is no sysroot to keep in sync. The vendor Qt 5.15.8 cross kit (<code>1-Doc/extendCode/QT/ubuntu20.04</code>) is for when you also want to deploy a newer Qt; '
              'that means copying its libraries to the board as well.')),
        KEYWORDS(['<b>CMake</b>: generates the build files; <code>find_package</code> finds a library with its own CMake config (OpenCV, Qt), <code>find_library</code> finds a plain <code>.so</code> (librknnrt).',
                  '<b>moc / AUTOMOC</b>: Qt\'s meta-object compiler makes the code for signals and slots; AUTOMOC runs it for you.',
                  '<b>header-only</b>: the classes live in <code>.hpp</code> files and are compiled into each program that includes them.',
                  '<b>native build</b>: compile on the machine that runs the program; <b>cross-compile</b>: build on a PC for another CPU.'])),
    steps=(
        STEP(1, 'Configure and build (about 1 minute)',
             CMD('board', '''cd ~/claude-lab/app
rm -rf build/cpp && cmake -S cpp -B build/cpp | grep -E 'OpenCV|Configuring done'
cmake --build build/cpp -j4 | grep -E 'Built target' '''),
             REF('L12_cpp.txt', 'cmake -S cpp')),
        STEP(2, 'Photo: same answer as Python',
             CMD('board', '''./build/yolo_cpp assets/bus.jpg --model yolov8n
./build/yolo_cpp assets/bus.jpg --model yolov5s'''),
             OUT(ref('L12_cpp.txt', 'bus.jpg --model yolov8n') + '\n---\n' + ref('L12_cpp.txt', 'bus.jpg --model yolov5s')),
             P('Same detections and scores as <code>py/detect.py</code> (L07) — the int8 decoder matches the float one. <code>npu set+run+get</code> is ~50 ms instead of ~78 ms in '
               'Python for a single photo, mostly thanks to int8 outputs.')),
        STEP(3, 'MP4 file with 1, 2, 3 workers',
             CMD('board', '''for w in 1 2 3; do ./build/yolo_cpp assets/test.mp4 --size 1280x720 --workers $w; done'''),
             OUT('\n'.join(ref('L12_cpp.txt', 'test.mp4 --size 1280x720 --workers %d' % w) for w in (1, 2, 3))),
             TABLE(['', 'Python (L09/L10)', 'C++'],
                   [['MP4 1280×720, 1 worker', '14.6 fps', '18.7–18.8 fps'],
                    ['MP4 1280×720, 2 workers', '17.3–17.7 fps', '21.9–22.2 fps'],
                    ['MP4 1280×720, 3 workers', '18.3 fps', '23.0–23.4 fps'],
                    ['OV8858 1280×960, 2 workers', '15.1 fps, latency 183 ms', '20.7 fps, latency 139 ms']]),
             P('The NPU time is the same; C++ saves CPU time per frame (int8 decode, no float conversion of 1.2 M values, no Python overhead), which raises the ceiling set by the single NPU core.')),
        STEP(4, 'Camera, and the Qt GUI',
             CMD('board', '''./build/yolo_cpp /dev/video0 --workers 2 --frames 300'''),
             REF('L12_cpp.txt', '/dev/video0'),
             CMD('desk', '''./build/yolo_cpp /dev/video0 --workers 2 --show
./build/qt_yolo_cpp                        # choose source/model, Start; slider = confidence'''),
             CMD('board', '''QT_QPA_PLATFORM=offscreen ./build/qt_yolo_cpp --source assets/test.mp4 --autostart --seconds 9 --screenshot results/l12/qt.png'''),
             REF('L12_cpp.txt', 'qt_yolo_cpp', grep='frames shown'),
             IMG('samples/images/l12_qt.png', 'results/l12/qt.png — C++ Qt Widgets app on the board (offscreen platform)', 760)),
        STEP(5, 'Read and change the code',
             UL(['<code>RknnYolo::decode_v8</code>: find where the threshold is quantized (<code>quant(logit(conf), ac)</code>) and where int8 values are de-quantized.',
                 '<code>Pipeline::next()</code> returns <code>FRAME</code>, <code>TIMEOUT</code> or <code>END</code>; a silent UDP stream gives TIMEOUTs, so <code>--seconds</code> still works.',
                 'Exercise: add <code>--classes person</code> to <code>yolo_cpp.cpp</code> (filter <code>dets</code> by <code>cls</code>) and rebuild with <code>cmake --build build/cpp</code>.',
                 'Exercise: in <code>qt_yolo_cpp.cpp</code> add a QCheckBox that toggles drawing labels.']))),
    tips=['Run the programs from <code>~/claude-lab/app</code>: model and label paths are relative (<code>models/...</code>, <code>assets/coco80.txt</code>).',
          'A Q_OBJECT class inside a .cpp needs <code>#include "file.moc"</code> at the end; with <code>CMAKE_AUTOMOC ON</code> CMake runs moc for you.',
          'Types sent through queued signals must be known to Qt\'s meta-type system; QImage, QString and QStringList already are. Your own structs need <code>qRegisterMetaType</code>.',
          'The pipeline\'s reader co-owns its state through a <code>shared_ptr</code>: if it is stuck in <code>read()</code> on a silent stream, the destructor detaches it instead of hanging.',
          'Build type defaults to Release (<code>-O3</code>); for debugging: <code>cmake -S cpp -B build/dbg -DCMAKE_BUILD_TYPE=Debug</code>.'],
    questions=[
        ('Why are the C++ detections identical to Python\'s although C++ never converts outputs to float?',
         P('Both compute the same math; C++ compares thresholds in the int8 domain and de-quantizes only the candidates. Order-preserving quantization does not change which cells pass.')),
        ('Where does the C++ version save time if the NPU time is equal?',
         P('Output conversion (int8 instead of float, only candidates), decode loops in compiled code, no Python/GIL overhead, fewer copies.')),
        ('What would you change to cross-compile instead of building on the board?',
         P('An aarch64 toolchain plus a sysroot with the board\'s OpenCV, Qt and librknnrt headers/libs (or the vendor Qt kit), a CMake toolchain file, and deploying the binary and any newer libraries.')),
        ('Why does <code>qt_yolo_cpp</code> copy the QImage before emitting it?',
         P('The QImage wraps <code>cv::Mat</code> memory that is reused for the next frame; the queued signal needs its own copy.'))],
    interview=[
        ('How would you structure a production C++ NPU app?',
         P('A model class owning the context (RAII), query-driven tensor handling, int8/zero-copy I/O, a bounded pipeline with one context per worker, '
           'clean shutdown with timeouts, metrics per stage, and a GUI or network output decoupled by queues/signals.')),
        ('Python and C++ give the same boxes but C++ is 25% faster. Is it worth it?',
         P('It depends on the margin you need: on this board it turns 17 fps into 22 fps and cuts latency ~25%. For a demo Python is enough; for a product the C++ path also gives tighter memory and startup control.'))],
    files=['<code>app/cpp/CMakeLists.txt</code> · <code>app/cpp/src/*.hpp</code> · <code>app/cpp/src/yolo_cpp.cpp</code> · <code>app/cpp/src/qt_yolo_cpp.cpp</code>'],
    done=['Both programs build on the board without warnings in the summary',
          'Your photo result matches Python and your fps table matches the reference within ~15%',
          'You added one small feature and rebuilt'],
)
