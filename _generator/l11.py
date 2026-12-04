from lib import *


def figure():
    f = Fig('l11', 496, 'Two threads in the Qt YOLO monitor and how they talk',
            'The GUI thread runs the Qt event loop and owns all widgets; DetectThread runs the detection. Clicking Start calls toggle(), '
            'which creates the thread, connects its frame signal to show_frame and starts it (1). run() opens the source and the '
            'pipeline (2). For every result the thread draws the boxes, converts to RGB, makes a QImage copy and emits frame (3); '
            'Qt queues the signal and runs show_frame in the GUI thread, which sets the pixmap and the statistics (4). Moving the '
            'slider calls set_conf, which the detectors read on the next frame (5). Stop or closing the window calls stop() (6).')
    f.panel(10, 10, 420, 440, 'GUI thread', 'Qt event loop · owns every widget', BLUE)
    f.panel(570, 10, 420, 440, 'DetectThread', 'QThread.run() · py/qt_yolo.py', PURPLE)
    f.box(26, 66, 388, 56, 'Start clicked → toggle()', ['create thread, connect frame → show_frame'], BLUE)
    f.arrow([(414, 94), (586, 94)], 'call', n=1, label='thread.start()')
    f.box(586, 66, 388, 56, 'run()', ['open_source() + Pipeline(workers)'], PURPLE, mono=True)
    f.arrow([(780, 122), (780, 150)], 'thin')
    f.badge(756, 136, 2)
    f.rect(578, 144, 404, 92, PURPLE, 'none', 10, 1.5, '6 4')
    f.text(970, 230, '↻ every frame', 12, PURPLE, 700, 'end')
    f.box(586, 150, 388, 62, 'for r in pipe.results():', ['draw boxes, BGR → RGB, QImage(...).copy()'], PURPLE, mono=True)
    f.arrow([(586, 190), (414, 190)], 'sig', n=3, label='frame.emit(qimg, info)', lpos=(500, 178))
    f.text(500, 212, 'queued to the GUI thread', 11.5, PURPLE, 400, 'middle', halo=True)
    f.box(26, 150, 388, 80, 'show_frame(qimg, info)', ['setPixmap(scaled image)', 'setText(fps, NPU, latency)', 'list of objects'],
          BLUE, mono=True)
    f.badge(22, 150, 4)
    f.box(26, 270, 388, 56, 'slider.valueChanged → on_conf(v)', ['label shows the new value'], BLUE)
    f.arrow([(414, 298), (586, 298)], 'call', n=5, label='thread.set_conf(c)')
    f.box(586, 270, 388, 56, 'set_conf(c)', ['each detector reads d.conf on the next frame'], PURPLE, mono=True)
    f.box(26, 356, 388, 56, 'Stop / closeEvent → thread.stop()', ['waits up to 5 s for run() to end'], BLUE)
    f.arrow([(414, 384), (586, 384)], 'call', n=6, label='stop()')
    f.box(586, 356, 388, 56, 'pipeline stops, run() returns', ['the thread ends; Start works again'], PURPLE)
    f.text(500, 474, 'Rule: only the GUI thread touches widgets; other threads emit signals.', 14, VERM, 700, 'middle')
    return f.html()


FIGURE = figure()


LAB = dict(
    num=11, file='L11_qt_python.html', title='Qt basics with PyQt5, then a YOLO monitor',
    zh='Qt 基础（PyQt5）与 YOLO 监视界面',
    goal=P('Learn the Qt ideas a vision GUI needs — event loop, widgets in layouts, <b>signals and slots</b> 信号与槽, timers, worker threads — and use them to build '
           'a YOLO monitor on the HDMI desktop: choose source and model, change the confidence live, see fps/latency and the objects in each frame.'),
    outline=['QApplication and the event loop; why the GUI must never block',
             'Widgets and layouts (QLabel, QSlider, QPushButton, QComboBox, QFormLayout)',
             'Signals → slots; custom signals with <code>pyqtSignal</code>',
             'QThread: heavy work off the GUI thread; queued connections deliver results safely',
             'Frames into the GUI: NumPy BGR → RGB → QImage → QPixmap',
             'Running on the board\'s desktop, offscreen tests and screenshots'],
    background=(
        READ('Numbers 1 to 6 are the order. The GUI thread (left) never runs detection; the worker thread (right) never touches a widget.'),
        FIGURE,
        P('A signal emitted in another thread is <b>queued</b>: Qt copies the arguments and runs the slot later in the receiver\'s thread. That is why the worker emits a '
          '<code>QImage</code> made with <code>.copy()</code> (it must own its pixels; the NumPy buffer is reused for the next frame). The board has Qt 5.12.8 and '
          'PyQt5 5.14.1 (installed in L00).'),
        BOX('tip', 'Why not run the detection in the GUI thread?',
            UL(['One frame takes 50–70 ms. In the GUI thread, the window would freeze for that long on every frame: no repaint, no slider, no Stop button.',
                'Widgets are not thread-safe: calling <code>setPixmap()</code> from the worker can crash at random. The queued signal is the safe hand-over.',
                'The slider uses a plain method call (number 5): setting one number that the workers read is safe enough here; anything bigger should go through a signal too.'])),
        KEYWORDS(['<b>event loop</b>: the GUI thread\'s loop that handles clicks, timers, repaints and queued signals one after another.',
                  '<b>signal / slot</b>: Qt\'s way to call a function (slot) when something happens (signal); <code>connect()</code> links them.',
                  '<b>queued connection</b>: used automatically between threads; the call is put into the receiver\'s event loop.',
                  '<b>QThread</b>: a thread object; its <code>run()</code> method is the code that runs in the new thread.',
                  '<b>QImage / QPixmap</b>: QImage holds pixels in memory (any thread); QPixmap is for showing on screen (GUI thread only).'])),
    steps=(
        STEP(1, 'Qt basics in one window',
             CMD('desk', '''cd ~/claude-lab/app
python3 py/qt_hello.py'''),
             P('Move the slider (signal <code>valueChanged(int)</code> → slot <code>on_slider</code>), watch the timer tick every 100 ms, press <i>Start worker</i>: the progress bar '
               'is driven by a <code>QThread</code> through a custom signal while the window stays responsive. Read the 100-line file top to bottom.'),
             P('The same program without a screen (useful from ssh or in a script):'),
             CMD('board', '''QT_QPA_PLATFORM=offscreen python3 py/qt_hello.py --screenshot results/l11/hello.png --quit-after 2.5'''),
             REF('L11_qt.txt', 'qt_hello')),
        STEP(2, 'The YOLO monitor',
             CMD('desk', '''python3 py/qt_yolo.py                                   # choose a source and model, press Start
python3 py/qt_yolo.py --source /dev/video0 --autostart --fullscreen'''),
             P('Try: switch the model while stopped, move the confidence slider while running (boxes appear/disappear on the next frame), tick <i>record</i> '
               '(writes <code>results/gui.mp4</code>), choose <i>UDP stream from PC</i> and start <code>host/push_stream.sh</code> on WSL.')),
        STEP(3, 'Automated check with a screenshot',
             CMD('board', '''QT_QPA_PLATFORM=offscreen python3 py/qt_yolo.py --source assets/test.mp4 --size 1280x720 --autostart --seconds 9 --screenshot results/l11/gui.png'''),
             REF('L11_qt.txt', 'qt_yolo', grep='saved'),
             IMG('samples/images/l11_gui.png', 'results/l11/gui.png — PyQt5 monitor rendered on the board (offscreen platform)', 760),
             P('The MP4 entry plays in realtime mode (24 fps source, newest frame wins), so <code>dropped</code> counts frames the detector skipped. '
               'On the HDMI desktop the same window appears with the XFCE theme.'))),
    tips=['<code>libGL error: failed to load driver: rockchip</code> on start is harmless: Qt falls back to software rendering for widgets.',
          'Never call <code>time.sleep</code> or run inference in a slot: the window freezes. Put blocking work in a QThread (or a Python thread that emits signals).',
          'Scale the pixmap to the label size in the GUI thread (<code>Qt.SmoothTransformation</code>); for very high fps use <code>FastTransformation</code>.',
          'Qt 5.12 has no <code>QImage.Format_BGR888</code> (added in 5.14), hence the BGR→RGB conversion before building the QImage.',
          'If nothing appears from ssh: <code>echo $DISPLAY</code> must be <code>:0</code> (the scripts set it) and the desktop must be logged in as <code>cat</code> (it is, on tty7).'],
    questions=[
        ('Why must the worker emit <code>QImage(...).copy()</code> and not the QImage that wraps the NumPy array?',
         P('The signal is queued; by the time the slot runs, the worker may have overwritten or freed that NumPy buffer. <code>copy()</code> gives the QImage its own memory.')),
        ('The confidence slider is in the GUI thread, the detector in another thread. How does the new value get there safely?',
         P('<code>set_conf</code> writes a plain float attribute that each detector reads at the start of the next frame; a single attribute write is atomic in CPython. '
           'For anything more complex, send it with a signal or protect it with a lock.')),
        ('What is the difference between a direct and a queued connection?',
         P('Direct: the slot runs immediately in the emitting thread. Queued: the call is posted to the receiver\'s event loop. Qt chooses queued automatically when the threads differ.')),
        ('Why does <code>qt_yolo.py</code> also work with <code>QT_QPA_PLATFORM=offscreen</code>?',
         P('Qt renders widgets into memory without a display server; <code>grab()</code> then saves the window. Good for CI and for ssh sessions.'))],
    interview=[
        ('How do you keep a Qt GUI responsive while running inference at 20 fps?',
         P('Inference in worker threads, results passed by queued signals with owned image data, GUI only paints the latest frame (drop if a newer one is waiting), '
           'no blocking calls in slots, and scaling/drawing kept cheap.')),
        ('Explain signals and slots to someone from a callback background.',
         P('A typed, many-to-many callback mechanism managed by Qt: a signal declares an event, <code>connect</code> binds slots, and Qt handles thread hopping (queued delivery) and disconnection when objects die.'))],
    files=['<code>app/py/qt_hello.py</code> · <code>app/py/qt_yolo.py</code> (uses <code>pipeline.py</code>, <code>sources.py</code>, <code>yolo.py</code>)'],
    done=['You saw qt_hello and qt_yolo on the HDMI screen and changed the confidence live',
          'The offscreen screenshot looks like the reference',
          'You can explain why the worker emits a copied QImage'],
)
