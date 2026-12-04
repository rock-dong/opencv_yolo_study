from lib import *


def figure():
    f = Fig('l04', 440, 'One call of rknn.inference(): CPU work before and after the NPU',
            'Your program prepares a 224 by 224 RGB image and calls rknn.inference with a (1, 224, 224, 3) uint8 NHWC array (1). '
            'librknnrt quantizes it to int8 and converts the layout on the CPU, then the NPU runs the int8 graph in 11 ms (2). '
            'The int8 outputs come back (3), the runtime de-quantizes them to float32 on the CPU and returns a (1, 1000) array (4); '
            'your program applies softmax and prints the top-5 labels (5).')
    f.panel(10, 10, 330, 400, 'your program', 'py/classify.py (Python)', BLUE)
    f.panel(380, 10, 300, 400, 'librknnrt 1.5.0', 'runs on the CPU', PURPLE)
    f.panel(720, 10, 270, 400, 'NPU', 'fde40000.npu', GREY)
    f.box(26, 70, 298, 62, 'prepare the image', ['imread → resize 224 × 224 → BGR2RGB'], BLUE)
    f.arrow([(175, 132), (175, 152)], 'thin')
    f.box(26, 152, 298, 62, 'rknn.inference(inputs=[rgb[None]])', ['(1, 224, 224, 3) uint8 · NHWC'], BLUE, mono=True, tsize=12.5)
    f.arrow([(324, 183), (396, 183)], 'data', n=1)
    f.box(396, 152, 268, 62, 'quantize the input', ['uint8 → int8, NHWC → NPU layout'], PURPLE)
    f.arrow([(664, 183), (736, 183)], 'data', n=2)
    f.box(736, 152, 238, 150, 'run the int8 graph', ['resnet18 on this board:', '11 ms per run'], GREY, center=True)
    f.arrow([(736, 271), (664, 271)], 'ret', n=3)
    f.box(396, 240, 268, 62, 'de-quantize the outputs', ['int8 → float32 (CPU)'], PURPLE)
    f.arrow([(396, 271), (324, 271)], 'ret', n=4)
    f.box(26, 240, 298, 62, 'outputs[0]', ['(1, 1000) float32 scores (logits)'], BLUE, mono=True)
    f.arrow([(175, 302), (175, 330)], 'call', n=5, at=(151, 316))
    f.box(26, 330, 298, 62, 'softmax → top-5', ['labels from assets/imagenet1000.txt'], BLUE)
    f.text(530, 345, 'input tensor: zero point −13, scale 0.018', 12, PURPLE, 400, 'middle')
    f.text(530, 364, '(from rknn_info, L05)', 12, PURPLE, 400, 'middle')
    f.legend(14, 428, [('arrow', 'data', 'tensor to the next stage'), ('arrow', 'ret', 'result back'), ('arrow', 'call', 'your next step')])
    return f.html()


FIGURE = figure()


LAB = dict(
    num=4, file='L04_npu_python.html', title='First NPU program: RKNNLite, a known answer, and timing',
    zh='第一个 NPU 程序：RKNNLite 推理、已知答案与计时',
    goal=P('Run a model on the RK3566 NPU from Python with <code>RKNNLite</code>: load, init, inference, release. Check the answer on a photo whose '
           'label you know, time repeated runs the right way (warm-up, median, P95 第95百分位), and recognise the model-version error before it costs you an afternoon.'),
    outline=['The four calls: <code>load_rknn → init_runtime → inference → release</code>',
             'What goes in (uint8 RGB, NHWC) and what comes out (float32 by default)',
             'Classification with ResNet18: logits → softmax → top-5',
             'Timing: warm-up, median, P95; what the Python timer includes',
             'The RKNN file format version and the <code>Invalid RKNN model version 6</code> error'],
    background=(
        READ('Numbers 1 to 5 are one call of <code>rknn.inference()</code>. Only number 2 runs on the NPU; the runtime converts on the CPU before and after it.'),
        FIGURE,
        P('<code>py/npu.py</code> wraps RKNNLite in a class <code>Npu</code>: it checks the file version first, raises clear errors, and hides one harmless '
          'librknnrt warning that is printed for every output on every run (<code>size_with_stride larger than model origin size</code>; set '
          '<code>CLAB_RKNN_WARN=1</code> to see it). The <code>I RKNN</code> lines that remain tell you runtime, driver, model toolkit and target — read them every time.'),
        BOX('tip', 'Why are the outputs float32 when the NPU computes int8?',
            P('RKNNLite asks the runtime for float outputs, so the runtime de-quantizes every output value on the CPU (number 4). '
              'For resnet18 that is 1000 numbers — nothing. For yolov8n it is about 1.2 million numbers per frame and costs about 17 ms; '
              'L05 shows how the C API skips it (<code>want_float = 0</code>).')),
        KEYWORDS(['<b>NHWC / NCHW</b>: the order of a tensor\'s axes. NHWC = batch, height, width, channels (how OpenCV stores an image); NCHW = channels first (how ONNX models usually store it).',
                  '<b>quantize / de-quantize</b>: real value ↔ int8 with <code>real = (q − zero_point) × scale</code> (L05).',
                  '<b>logits</b>: raw scores before softmax; softmax turns them into probabilities that sum to 1.',
                  '<b>top-5</b>: the five classes with the highest probability.'])),
    steps=(
        STEP(1, 'Classify a photo with a known answer',
             CMD('board', '''cd ~/claude-lab/app
python3 py/classify.py assets/space_shuttle_224.jpg'''),
             REF('L04_classify.txt', 'space_shuttle', info=True),
             P('Three facts from the <code>I RKNN</code> lines: runtime 1.5.0, driver 0.8.2, and a model made by toolkit 1.5.0 for <code>rk3566</code> '
               '(format version 4). 15.8 ms per call: the pure NPU time is 11.3 ms (L05); the rest is Python, input conversion and output de-quantization.')),
        STEP(2, 'A harder photo',
             CMD('board', '''python3 py/classify.py assets/bus.jpg --runs 20'''),
             REF('L04_classify.txt', 'bus.jpg', grep=r'^\s+[0-9]|^RKNN'),
             P('"minibus" is a reasonable ImageNet label for this bus. ResNet18 answers <i>what is in the picture</i> with one label; it cannot say <i>where</i> '
               'or <i>how many</i> — that is what YOLO adds (L07).')),
        STEP(3, 'See the version error once',
             P('Copy the vendor ResNet18 from the 2026 AI archive (made with toolkit 2.x) and load it with plain RKNNLite:'),
             CMD('wsl', '''scp /mnt/d/RockChip/1-Doc/extendCode/AI/lubancat_ai_manual_code_20260921/dev_env/rknn_toolkit_lite2/examples/resnet18/resnet18_for_rk3566_rk3568.rknn \\
    cat@192.168.3.45:/tmp/'''),
             CMD('board', '''od -An -tu4 -j8 -N4 /tmp/resnet18_for_rk3566_rk3568.rknn       # format version field
python3 -c "from rknnlite.api import RKNNLite; r=RKNNLite(); r.load_rknn('/tmp/resnet18_for_rk3566_rk3568.rknn'); print(r.init_runtime())"'''),
             OUT('''           6
''' + ref('L06_convert.txt', 'RKNNLite()', grep=r'RKNN|Exception|Catch', info=True)),
             P('<code>6, 4</code> means "file is v6, I understand up to v4". <code>load_rknn</code> succeeds (it only reads the file); <code>init_runtime</code> fails. '
               'Our <code>Npu</code> class checks bytes 8–11 before calling the runtime and tells you to rebuild with toolkit 1.5.0 (L06).')),
        STEP(4, 'Read the code',
             UL(['<code>py/classify.py</code>: preprocessing, softmax, top-5, timing loop with 5 warm-up runs.',
                 '<code>py/npu.py</code>: <code>model_file_version()</code>, <code>Npu.run()</code> adds the batch dimension (<code>rgb[None]</code>).',
                 'Change <code>--runs</code> to 200 and compare median and P95: P95 tells you about the occasional slow run that a mean hides.']),
             BOX('note', 'Read the diagram',
                 P('Follow the last four boxes in order 15 → 16 → 17 → 18. The code prints the top five, times the calls, prints the timing results, and then releases the model. '
                   'In box 6, <code>__enter__()</code> belongs to the course’s <code>Npu</code>. Between boxes 8 and 9, <code>Npu.run()</code> calls Rockchip’s <code>RKNNLite.inference()</code>.')),
             '<div style="max-width:600px;margin-inline:auto">'
             + IMG('samples/images/l04_resnet18_python_flow.png', 'ResNet18 flow through classify.py and npu.py on the RK3566.')
             + '</div>')),
    tips=['The model expects <b>RGB</b>, 224×224, uint8. Mean/std normalization is inside the model (set at conversion), so do <b>not</b> divide by 255 yourself.',
          'The first inference after <code>init_runtime</code> is slower (memory setup); always warm up before timing.',
          'RKNNLite returns float32 by default; the runtime de-quantizes every output on the CPU. For big outputs (YOLO) that costs 11–17 ms per frame (L05).',
          '<code>init_runtime(core_mask=...)</code> exists for multi-core NPUs (RK3588); the RK3566 has one NPU core.',
          'Always <code>release()</code> (or use <code>with Npu(...) as npu:</code>): every context holds DMA memory on the NPU side.'],
    questions=[
        ('<code>load_rknn</code> returned 0 but <code>init_runtime</code> failed. What do you look at?',
         P('The <code>E RKNN</code> lines just before the exception: version mismatch (<code>Invalid RKNN model version</code>), wrong target platform, or driver errors in <code>dmesg</code>.')),
        ('Why is the measured call (15.8 ms) longer than the NPU time (11.3 ms)?',
         P('The Python call also converts the uint8 NHWC input to the model\'s int8 layout, waits for the job, and converts the int8 output to float32, plus Python overhead.')),
        ('Why report median and P95 instead of the mean?',
         P('Run times have a long tail (scheduler, DVFS, other processes). The median is the typical run; P95 shows how bad the slow runs get. A mean mixes both.')),
        ('The top-5 percentages sum to ~100% on the shuttle but not on the bus. Why?',
         P('On the bus the probability mass is spread over many related classes (minibus, minivan, police van, ...), and only five are printed.'))],
    interview=[
        ('Describe the minimal code to run an RKNN model in Python on a Rockchip board.',
         P('<code>r = RKNNLite(); r.load_rknn(path); r.init_runtime(); outs = r.inference(inputs=[img_nhwc_uint8_with_batch]); r.release()</code>, with preprocessing '
           'that matches the conversion config (size, colour order, normalization inside or outside the model).')),
        ('How do you make sure a benchmark number is honest?',
         P('Warm up, fix the input, measure many runs, report median and P95, say exactly what the timer includes (pure NPU, API call, full frame), '
           'and record versions (runtime, driver, model) and clock settings.'))],
    files=['<code>app/py/classify.py</code> · <code>app/py/npu.py</code> · <code>app/models/resnet18_rk3566.rknn</code> (toolkit 1.5.0, from Rockchip GitHub v1.5.0) · '
           '<code>app/assets/imagenet1000.txt</code>'],
    done=['"space shuttle" at the top, ~15 ms median on your board',
          'You saw the v6 error and can explain "6, 4"',
          'You can say what the Python timer includes and what it does not'],
)
