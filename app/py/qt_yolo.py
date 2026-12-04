"""L11 part 2: a PyQt5 YOLO monitor for the HDMI desktop.

  DISPLAY=:0 python3 py/qt_yolo.py                                   # pick source/model, press Start
  DISPLAY=:0 python3 py/qt_yolo.py --source /dev/video0 --autostart
  python3 py/qt_yolo.py --source assets/test.mp4 --autostart --seconds 8 --screenshot results/l11/gui.png

The detection pipeline (L09/L10) runs in a QThread. Each annotated frame travels to the GUI thread
as a QImage through a signal; the GUI only paints. Sliders change the detector settings live.
"""
import argparse
import os
import sys
import time

import cv2
from PyQt5.QtCore import QThread, QTimer, Qt, pyqtSignal
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtWidgets import (QApplication, QCheckBox, QComboBox, QFormLayout, QHBoxLayout, QLabel,
                             QListWidget, QMainWindow, QPushButton, QSlider, QSpinBox, QVBoxLayout, QWidget)

from common import FpsMeter, draw_detections, load_labels, probability
from pipeline import Pipeline
from sources import open_source, parse_size
from yolo import ZOO, Detector

LABELS = load_labels()
SOURCES = [("OV8858 camera", "/dev/video0", "1280x960"), ("USB camera", "/dev/video9", "640x480"),
           ("MP4 file (paced)", "assets/test.mp4", "1280x720"), ("UDP stream from PC", "udp://:5000", "1280x720"),
           ("Photo", "assets/bus.jpg", "")]


class DetectThread(QThread):
    frame = pyqtSignal(QImage, dict)
    failed = pyqtSignal(str)

    def __init__(self, source, size, model, conf, workers, record):
        super().__init__()
        self.args = (source, size, model, conf, workers, record)
        self.conf = conf
        self.running = True
        self.pipe = None

    def set_conf(self, conf):
        self.conf = conf
        for d in (self.pipe.detectors if self.pipe else []):
            d.conf = conf                       # read by the worker on the next frame

    def run(self):
        source, size, model, conf, workers, record = self.args
        writer = None
        try:
            realtime = not source.startswith(("/dev/", "udp://")) and not source.endswith(".jpg")
            reader = open_source(source, parse_size(size), realtime=realtime)
            self.pipe = Pipeline(reader, lambda: Detector(model, self.conf), workers)
            meter = FpsMeter()
            for r in self.pipe.results():
                if not self.running:
                    break
                if r is None:                      # no new frame yet (live source)
                    continue
                img = draw_detections(r["frame"], r["dets"], LABELS)
                if record:
                    if writer is None:
                        writer = cv2.VideoWriter(
                            "appsrc ! videoconvert ! video/x-raw,format=NV12 ! mpph264enc ! h264parse ! "
                            "mp4mux ! filesink location=%s" % record, cv2.CAP_GSTREAMER, 0,
                            15 if reader.live else (reader.fps or 25),
                            (img.shape[1], img.shape[0]), True)
                    writer.write(img)
                rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                qimg = QImage(rgb.data, rgb.shape[1], rgb.shape[0], rgb.strides[0], QImage.Format_RGB888).copy()
                info = dict(fps=meter.tick(), npu=r["npu_ms"], latency=r["latency_ms"], source=reader.name,
                            dropped=self.pipe.dropped,
                            objects=["%s %.2f" % (LABELS[int(d[5])], d[4]) for d in r["dets"]])
                self.frame.emit(qimg, info)
                if reader.name.startswith("image"):
                    while self.running:            # keep the photo on screen until Stop
                        time.sleep(0.1)
        except Exception as e:  # noqa: BLE001 - show any source/model error in the GUI
            self.failed.emit(str(e))
        finally:
            if writer is not None:
                writer.release()
            if self.pipe:
                self.pipe.close()

    def stop(self):
        self.running = False
        if self.pipe:
            self.pipe.stop.set()
        self.wait(5000)


class Window(QMainWindow):
    def __init__(self, args):
        super().__init__()
        self.setWindowTitle("claude-lab · RK3566 YOLO monitor")
        self.thread = None
        self.video = QLabel("press Start")
        self.video.setAlignment(Qt.AlignCenter)
        self.video.setMinimumSize(640, 480)
        self.video.setStyleSheet("background:#111;color:#ccc")

        self.source = QComboBox()
        for title, src, size in SOURCES:
            self.source.addItem("%s  (%s)" % (title, src), (src, size))
        if args.source:
            self.source.addItem(args.source, (args.source, args.size or ""))
            self.source.setCurrentIndex(self.source.count() - 1)
        self.model = QComboBox()
        self.model.addItems(sorted(ZOO))
        self.model.setCurrentText(args.model)
        self.conf = QSlider(Qt.Horizontal)
        self.conf.setRange(5, 95)
        self.conf.setValue(int(args.conf * 100))
        self.conf_label = QLabel("%.2f" % args.conf)
        self.conf.valueChanged.connect(self.on_conf)
        self.workers = QSpinBox()
        self.workers.setRange(1, 3)
        self.workers.setValue(args.workers)
        self.record = QCheckBox("record results/gui.mp4")
        self.start = QPushButton("Start")
        self.start.clicked.connect(self.toggle)
        self.stats = QLabel("-")
        self.stats.setWordWrap(True)
        self.objects = QListWidget()

        form = QFormLayout()
        form.addRow("Source", self.source)
        form.addRow("Model", self.model)
        conf_row = QHBoxLayout()
        conf_row.addWidget(self.conf, 1)
        conf_row.addWidget(self.conf_label)
        form.addRow("Confidence", conf_row)
        form.addRow("NPU workers", self.workers)
        form.addRow(self.record)
        side = QVBoxLayout()
        side.addLayout(form)
        side.addWidget(self.start)
        side.addWidget(self.stats)
        side.addWidget(QLabel("Objects in this frame"))
        side.addWidget(self.objects, 1)
        panel = QWidget()
        panel.setLayout(side)
        panel.setFixedWidth(330)
        root = QWidget()
        row = QHBoxLayout(root)
        row.addWidget(self.video, 1)
        row.addWidget(panel)
        self.setCentralWidget(root)
        self.frames = 0

    def on_conf(self, v):
        self.conf_label.setText("%.2f" % (v / 100))
        if self.thread:
            self.thread.set_conf(v / 100)

    def toggle(self):
        if self.thread and self.thread.isRunning():
            self.thread.stop()
            self.thread = None
            self.start.setText("Start")
            return
        src, size = self.source.currentData()
        record = None
        if self.record.isChecked():
            os.makedirs("results", exist_ok=True)
            record = "results/gui.mp4"
        self.thread = DetectThread(src, size, self.model.currentText(), self.conf.value() / 100,
                                   self.workers.value(), record)
        self.thread.frame.connect(self.show_frame)       # queued: worker thread -> GUI thread
        self.thread.failed.connect(lambda msg: self.stats.setText("error: " + msg))
        self.thread.start()
        self.start.setText("Stop")

    def show_frame(self, qimg, info):
        self.frames += 1
        pix = QPixmap.fromImage(qimg).scaled(self.video.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.video.setPixmap(pix)
        self.stats.setText("%s\n%.1f fps | NPU %.0f ms | latency %.0f ms | dropped %d" % (
            info["source"], info["fps"], info["npu"], info["latency"], info["dropped"]))
        self.objects.clear()
        self.objects.addItems(info["objects"])

    def closeEvent(self, event):
        if self.thread:
            self.thread.stop()
        event.accept()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--source")
    p.add_argument("--size")
    p.add_argument("--model", default="yolov8n", choices=sorted(ZOO))
    p.add_argument("--conf", type=probability, default=0.25)
    p.add_argument("--workers", type=int, default=2)
    p.add_argument("--autostart", action="store_true")
    p.add_argument("--fullscreen", action="store_true")
    p.add_argument("--seconds", type=float, default=0, help="quit after this many seconds")
    p.add_argument("--screenshot", help="save the window just before quitting")
    a = p.parse_args()
    if not os.environ.get("DISPLAY") and not os.environ.get("QT_QPA_PLATFORM"):
        os.environ["DISPLAY"] = ":0"
    app = QApplication(sys.argv[:1])
    w = Window(a)
    w.resize(1280, 760)
    w.showFullScreen() if a.fullscreen else w.show()
    if a.autostart:
        QTimer.singleShot(200, w.toggle)
    if a.seconds:
        def finish():
            if a.screenshot:
                os.makedirs(os.path.dirname(a.screenshot) or ".", exist_ok=True)
                w.grab().save(a.screenshot)
                print("saved", a.screenshot, "| frames shown", w.frames, "|", w.stats.text().replace("\n", " | "))
            w.close()
        QTimer.singleShot(int(a.seconds * 1000), finish)
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
