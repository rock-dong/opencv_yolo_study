"""L11 part 1: the Qt ideas a YOLO GUI needs, in one small PyQt5 window.

  DISPLAY=:0 python3 py/qt_hello.py                    # on the HDMI desktop
  QT_QPA_PLATFORM=offscreen python3 py/qt_hello.py --screenshot results/l11/hello.png --quit-after 1.5

Concepts: QApplication + event loop, widgets in layouts, signals -> slots, QTimer, and a QThread
worker that reports back through a signal (never touch widgets from another thread).
"""
import argparse
import os
import sys
import time

from PyQt5.QtCore import QThread, QTimer, Qt, pyqtSignal
from PyQt5.QtWidgets import (QApplication, QHBoxLayout, QLabel, QProgressBar, QPushButton, QSlider,
                             QVBoxLayout, QWidget)


class Worker(QThread):
    progress = pyqtSignal(int)            # custom signal: emitted in the worker thread,
    finished_text = pyqtSignal(str)       # delivered to slots in the GUI thread (queued connection)

    def run(self):                        # runs in the new thread
        for i in range(1, 101):
            time.sleep(0.02)              # pretend to do work (e.g. one NPU inference)
            self.progress.emit(i)
        self.finished_text.emit("worker done in its own thread")


class Hello(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("claude-lab · Qt basics")
        self.ticks = 0
        self.slider_label = QLabel("confidence 0.25")
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(5, 95)
        self.slider.setValue(25)
        self.slider.valueChanged.connect(self.on_slider)          # signal -> slot
        self.clock = QLabel("timer ticks: 0")
        self.bar = QProgressBar()
        self.status = QLabel("press Start")
        self.button = QPushButton("Start worker")
        self.button.clicked.connect(self.on_start)

        row = QHBoxLayout()
        row.addWidget(self.slider_label)
        row.addWidget(self.slider, 1)
        layout = QVBoxLayout(self)
        layout.addLayout(row)
        layout.addWidget(self.clock)
        layout.addWidget(self.bar)
        layout.addWidget(self.button)
        layout.addWidget(self.status)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.on_tick)
        self.timer.start(100)                                      # every 100 ms, in the GUI thread
        self.worker = Worker()
        self.worker.progress.connect(self.bar.setValue)
        self.worker.finished_text.connect(self.status.setText)

    def on_slider(self, value):
        self.slider_label.setText("confidence %.2f" % (value / 100))

    def on_tick(self):
        self.ticks += 1
        self.clock.setText("timer ticks: %d" % self.ticks)

    def on_start(self):
        if not self.worker.isRunning():
            self.status.setText("worker running ...")
            self.worker.start()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--screenshot")
    p.add_argument("--quit-after", type=float, default=0)
    a = p.parse_args()
    if not os.environ.get("DISPLAY") and not os.environ.get("QT_QPA_PLATFORM"):
        os.environ["DISPLAY"] = ":0"
    app = QApplication(sys.argv[:1])
    w = Hello()
    w.resize(420, 200)
    w.show()
    if a.quit_after:
        w.button.click()
        w.slider.setValue(60)

        def finish():
            if a.screenshot:
                os.makedirs(os.path.dirname(a.screenshot) or ".", exist_ok=True)
                w.grab().save(a.screenshot)
                print("saved", a.screenshot, "| ticks", w.ticks, "| progress", w.bar.value(), "|", w.status.text())
            w.worker.wait()
            app.quit()
        QTimer.singleShot(int(a.quit_after * 1000), finish)
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
