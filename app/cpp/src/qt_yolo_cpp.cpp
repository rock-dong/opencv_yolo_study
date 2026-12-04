// qt_yolo_cpp.cpp - L12: Qt 5 Widgets front end for the C++ pipeline.
//
//   DISPLAY=:0 ./build/qt_yolo_cpp                       choose a source, press Start
//   ./build/qt_yolo_cpp --source assets/test.mp4 --autostart --seconds 8 --screenshot results/l12/qt.png
//
// A QThread runs Pipeline::next() in a loop and emits each annotated frame as a QImage.
// Signals that cross threads are queued: the slot runs later in the GUI thread, which paints.
#include <QApplication>
#include <QCheckBox>
#include <QComboBox>
#include <QDir>
#include <QFileInfo>
#include <QFormLayout>
#include <QHBoxLayout>
#include <QImage>
#include <QLabel>
#include <QListWidget>
#include <QMainWindow>
#include <QPixmap>
#include <QPushButton>
#include <QSlider>
#include <QSpinBox>
#include <QThread>
#include <QTimer>
#include <QVBoxLayout>

#include <deque>
#include <fstream>

#include "pipeline.hpp"

static std::vector<std::string> g_labels;

class DetectThread : public QThread {
    Q_OBJECT
public:
    DetectThread(QString src, int w, int h, QString model, float conf, int workers)
        : src_(src), w_(w), h_(h), model_(model), conf_(conf), workers_(workers) {}
    void set_conf(float c)
    {
        conf_ = c;
        std::lock_guard<std::mutex> lk(mu_);
        if (pipe_)
            pipe_->set_conf(c);
    }
    void stop()
    {
        running_ = false;
        {
            std::lock_guard<std::mutex> lk(mu_);
            if (pipe_)
                pipe_->stop();
        }
        wait(5000);
    }

signals:
    void frame(QImage img, QString stats, QStringList objects);
    void failed(QString msg);

protected:
    void run() override
    {
        try {
            std::string s = src_.toStdString();
            bool realtime = !(s.rfind("/dev/", 0) == 0 || s.rfind("udp://", 0) == 0);
            auto src = open_source(s, w_, h_, realtime);
            QString name = QString::fromStdString(src->name);
            {
                std::lock_guard<std::mutex> lk(mu_);
                pipe_.reset(new Pipeline(std::move(src), model_.toStdString(), workers_, conf_));
            }
            Result r;
            std::deque<std::chrono::steady_clock::time_point> ticks;   // frames per second over the last 30 frames
            while (running_) {
                int got = pipe_->next(r);
                if (got == Pipeline::END)
                    break;
                if (got == Pipeline::TIMEOUT)               // live source has no new frame yet
                    continue;
                ticks.push_back(std::chrono::steady_clock::now());
                if (ticks.size() > 30)
                    ticks.pop_front();
                double fps = ticks.size() < 2 ? 0 : (ticks.size() - 1) * 1000.0 /
                    std::chrono::duration<double, std::milli>(ticks.back() - ticks.front()).count();
                QStringList objs;
                for (const auto& d : r.dets) {
                    cv::rectangle(r.frame, cv::Point(d.x1, d.y1), cv::Point(d.x2, d.y2), cv::Scalar(40, 220, 90), 2);
                    cv::putText(r.frame, g_labels[d.cls], cv::Point(d.x1 + 2, std::max(14.f, d.y1 - 4)),
                                cv::FONT_HERSHEY_SIMPLEX, 0.6, cv::Scalar(40, 220, 90), 2);
                    objs << QString("%1 %2").arg(QString::fromStdString(g_labels[d.cls])).arg(d.score, 0, 'f', 2);
                }
                cv::Mat rgb;
                cv::cvtColor(r.frame, rgb, cv::COLOR_BGR2RGB);
                QImage img(rgb.data, rgb.cols, rgb.rows, int(rgb.step), QImage::Format_RGB888);
                emit frame(img.copy(), QString("%1\n%2 fps | NPU %3 ms (run %4) | latency %5 ms | dropped %6")
                                           .arg(name).arg(fps, 0, 'f', 1).arg(r.npu_ms, 0, 'f', 0)
                                           .arg(r.run_ms, 0, 'f', 0).arg(r.latency_ms, 0, 'f', 0)
                                           .arg(pipe_->dropped()), objs);
                if (name.startsWith("image"))
                    while (running_)
                        msleep(100);
            }
            if (!pipe_->error().empty())
                throw std::runtime_error(pipe_->error());
        } catch (const std::exception& e) {
            emit failed(e.what());
        }
        std::lock_guard<std::mutex> lk(mu_);
        pipe_.reset();
    }

private:
    QString src_;
    int w_, h_;
    QString model_;
    float conf_;
    int workers_;
    std::atomic<bool> running_{true};
    std::mutex mu_;
    std::unique_ptr<Pipeline> pipe_;
};

class Window : public QMainWindow {
    Q_OBJECT
public:
    int frames = 0;
    QLabel* stats;

    Window()
    {
        setWindowTitle("claude-lab · RK3566 YOLO (C++ / Qt)");
        video_ = new QLabel("press Start");
        video_->setAlignment(Qt::AlignCenter);
        video_->setMinimumSize(640, 480);
        video_->setStyleSheet("background:#111;color:#ccc");
        source_ = new QComboBox;
        source_->addItem("OV8858 camera (/dev/video0)", QStringList{"/dev/video0", "1280", "960"});
        source_->addItem("USB camera (/dev/video9)", QStringList{"/dev/video9", "640", "480"});
        source_->addItem("MP4 file (assets/test.mp4)", QStringList{"assets/test.mp4", "1280", "720"});
        source_->addItem("UDP stream from PC (:5000)", QStringList{"udp://:5000", "1280", "720"});
        source_->addItem("Photo (assets/bus.jpg)", QStringList{"assets/bus.jpg", "0", "0"});
        model_ = new QComboBox;
        for (const auto& kv : model_zoo())
            model_->addItem(QString::fromStdString(kv.first));
        model_->setCurrentText("yolov8n");
        conf_ = new QSlider(Qt::Horizontal);
        conf_->setRange(5, 95);
        conf_->setValue(25);
        auto conf_label = new QLabel("0.25");
        connect(conf_, &QSlider::valueChanged, this, [this, conf_label](int v) {
            conf_label->setText(QString::number(v / 100.0, 'f', 2));
            if (thread_)
                thread_->set_conf(v / 100.0f);
        });
        workers_ = new QSpinBox;
        workers_->setRange(1, 3);
        workers_->setValue(2);
        start_ = new QPushButton("Start");
        connect(start_, &QPushButton::clicked, this, &Window::toggle);
        stats = new QLabel("-");
        stats->setWordWrap(true);
        objects_ = new QListWidget;

        auto form = new QFormLayout;
        form->addRow("Source", source_);
        form->addRow("Model", model_);
        auto conf_row = new QHBoxLayout;
        conf_row->addWidget(conf_, 1);
        conf_row->addWidget(conf_label);
        form->addRow("Confidence", conf_row);
        form->addRow("NPU workers", workers_);
        auto side = new QVBoxLayout;
        side->addLayout(form);
        side->addWidget(start_);
        side->addWidget(stats);
        side->addWidget(new QLabel("Objects in this frame"));
        side->addWidget(objects_, 1);
        auto panel = new QWidget;
        panel->setLayout(side);
        panel->setFixedWidth(360);
        auto root = new QWidget;
        auto row = new QHBoxLayout(root);
        row->addWidget(video_, 1);
        row->addWidget(panel);
        setCentralWidget(root);
    }
    void select_source(const QString& spec)
    {
        source_->addItem(spec, QStringList{spec, "1280", "720"});
        source_->setCurrentIndex(source_->count() - 1);
    }
    ~Window() override { stop_thread(); }

public slots:
    void toggle()
    {
        if (thread_) {
            stop_thread();
            start_->setText("Start");
            return;
        }
        QStringList d = source_->currentData().toStringList();
        thread_ = new DetectThread(d[0], d[1].toInt(), d[2].toInt(), model_->currentText(), conf_->value() / 100.0f,
                                   workers_->value());
        connect(thread_, &DetectThread::frame, this, &Window::show_frame);     // queued across threads
        connect(thread_, &DetectThread::failed, this, [this](QString m) { stats->setText("error: " + m); });
        thread_->start();
        start_->setText("Stop");
    }
    void show_frame(QImage img, QString text, QStringList objs)
    {
        frames++;
        video_->setPixmap(QPixmap::fromImage(img).scaled(video_->size(), Qt::KeepAspectRatio, Qt::SmoothTransformation));
        stats->setText(text);
        objects_->clear();
        objects_->addItems(objs);
    }

private:
    QLabel* video_;
    QComboBox *source_, *model_;
    QSlider* conf_;
    QSpinBox* workers_;
    QPushButton* start_;
    QListWidget* objects_;
    DetectThread* thread_ = nullptr;

    void stop_thread()
    {
        if (thread_) {
            thread_->stop();
            delete thread_;
            thread_ = nullptr;
        }
    }
};

int main(int argc, char** argv)
{
    QString source, screenshot;
    bool autostart = false;
    double seconds = 0;
    for (int i = 1; i < argc; i++) {
        QString a = argv[i];
        if (a == "--source" && i + 1 < argc) source = argv[++i];
        else if (a == "--autostart") autostart = true;
        else if (a == "--seconds" && i + 1 < argc) seconds = atof(argv[++i]);
        else if (a == "--screenshot" && i + 1 < argc) screenshot = argv[++i];
    }
    if (!getenv("DISPLAY") && !getenv("QT_QPA_PLATFORM"))
        setenv("DISPLAY", ":0", 1);
    std::ifstream f("assets/coco80.txt");
    for (std::string line; std::getline(f, line);)
        if (!line.empty())
            g_labels.push_back(line);
    QApplication app(argc, argv);
    Window w;
    if (!source.isEmpty())
        w.select_source(source);
    w.resize(1280, 760);
    w.show();
    if (autostart)
        QTimer::singleShot(200, &w, &Window::toggle);
    if (seconds > 0)
        QTimer::singleShot(int(seconds * 1000), &w, [&] {
            if (!screenshot.isEmpty()) {
                QDir().mkpath(QFileInfo(screenshot).absolutePath());
                if (!w.grab().save(screenshot))
                    fprintf(stderr, "could not save %s\n", screenshot.toStdString().c_str());
            }
            printf("frames shown %d | %s\n", w.frames, w.stats->text().replace('\n', " | ").toStdString().c_str());
            w.close();
        });
    return app.exec();
}

#include "qt_yolo_cpp.moc"
