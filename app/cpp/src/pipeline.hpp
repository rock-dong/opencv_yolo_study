// pipeline.hpp - reader thread -> N NPU worker threads (one RKNN context each) -> in-order results.
// Live sources keep only the newest frame (low latency); files are processed frame by frame.
// next() waits at most timeout_ms, so a caller can stop even when a live stream goes silent.
// If a worker throws (NPU error), the pipeline stops, next() returns END and error() holds the message.
#pragma once

#include <atomic>
#include <chrono>
#include <condition_variable>
#include <deque>
#include <map>
#include <memory>
#include <mutex>
#include <thread>
#include <vector>

#include "rknn_yolo.hpp"
#include "sources.hpp"

struct Result {
    cv::Mat frame;
    std::vector<Det> dets;
    double read_ms = 0, prep_ms = 0, npu_ms = 0, post_ms = 0, run_ms = 0, latency_ms = 0;
    std::chrono::steady_clock::time_point t_cap;
};

class Pipeline {
public:
    enum { END = -1, TIMEOUT = 0, FRAME = 1 };
    std::vector<std::unique_ptr<RknnYolo>> models;

    Pipeline(std::unique_ptr<FrameSource> src, const std::string& model, int workers, float conf, int max_frames = 0)
        : st_(std::make_shared<State>())
    {
        st_->src = std::move(src);
        st_->max_frames = max_frames;
        st_->n_workers = workers;
        for (int i = 0; i < workers; i++) {
            models.emplace_back(new RknnYolo(model));
            models.back()->conf = conf;
        }
        std::shared_ptr<State> st = st_;          // the reader co-owns the state (see ~Pipeline)
        reader_ = std::thread([st] { read_loop(st); });
        for (auto& m : models)
            workers_.emplace_back([st, mp = m.get()] { work_loop(st, mp); });
    }

    ~Pipeline()
    {
        stop();
        for (auto& t : workers_)
            t.join();
        for (int i = 0; i < 20 && !st_->reader_done; i++)
            std::this_thread::sleep_for(std::chrono::milliseconds(50));
        if (st_->reader_done)
            reader_.join();
        else
            reader_.detach();   // blocked in read() on a silent live source; it keeps the state alive
    }

    const FrameSource& source() const { return *st_->src; }
    int read_count() const { return st_->read_count; }
    int dropped() const { return st_->dropped; }
    // Non-empty after a worker failed (for example rknn_run returned an error); next() then returns END.
    std::string error() const
    {
        std::lock_guard<std::mutex> lk(st_->mu);
        return st_->error;
    }
    void set_conf(float c)
    {
        for (auto& m : models)
            m->conf = c;
    }
    void stop()
    {
        st_->stop = true;
        st_->cv_in.notify_all();
        st_->cv_out.notify_all();
    }

    // FRAME: r holds the next frame (in order); TIMEOUT: nothing new yet; END: the source has ended.
    int next(Result& r, int timeout_ms = 500)
    {
        State& s = *st_;
        std::unique_lock<std::mutex> lk(s.mu);
        bool ready = s.cv_out.wait_for(lk, std::chrono::milliseconds(timeout_ms), [&] {
            return s.done.count(s.next) || s.ended == s.n_workers || s.stop;
        });
        if (s.done.count(s.next)) {
            r = std::move(s.done[s.next]);
            s.done.erase(s.next++);
            r.latency_ms = ms_since(r.t_cap);
            return FRAME;
        }
        return ready ? END : TIMEOUT;
    }

private:
    using Clock = std::chrono::steady_clock;
    struct Item {
        cv::Mat frame;
        Clock::time_point t;
        double read_ms;
        bool end;
    };
    struct State {
        std::unique_ptr<FrameSource> src;
        int max_frames = 0, n_workers = 0, seq = 0, next = 0, ended = 0;
        std::atomic<int> read_count{0}, dropped{0};
        std::atomic<bool> stop{false}, reader_done{false};
        std::mutex mu;
        std::condition_variable cv_in, cv_out;
        std::deque<Item> in;
        std::map<int, Result> done;
        std::string error;
    };
    std::shared_ptr<State> st_;
    std::thread reader_;
    std::vector<std::thread> workers_;

    static void read_loop(std::shared_ptr<State> st)
    {
        State& s = *st;
        const size_t cap = s.src->live ? 1 : 2 * s.n_workers;
        while (!s.stop && (!s.max_frames || s.read_count < s.max_frames)) {
            auto t = Clock::now();
            cv::Mat f;
            if (!s.src->read(f))
                break;
            double rms = ms_since(t);
            s.read_count++;
            std::unique_lock<std::mutex> lk(s.mu);
            if (s.src->live) {
                while (s.in.size() >= cap) {          // drop the stale frame, keep the newest
                    s.in.pop_front();
                    s.dropped++;
                }
            } else {
                s.cv_in.wait(lk, [&] { return s.in.size() < cap || s.stop; });
            }
            s.in.push_back({f, t, rms, false});
            s.cv_in.notify_one();
        }
        {
            std::lock_guard<std::mutex> lk(s.mu);
            for (int i = 0; i < s.n_workers; i++)
                s.in.push_back({cv::Mat(), Clock::now(), 0, true});
        }
        s.cv_in.notify_all();
        s.reader_done = true;
    }

    static void work_loop(std::shared_ptr<State> st, RknnYolo* m)
    {
        State& s = *st;
        for (;;) {
            Item it;
            int seq;
            {
                std::unique_lock<std::mutex> lk(s.mu);
                s.cv_in.wait(lk, [&] { return !s.in.empty() || s.stop; });
                if (s.stop || s.in.front().end) {
                    if (!s.stop)
                        s.in.pop_front();
                    s.ended++;
                    s.cv_out.notify_all();
                    s.cv_in.notify_all();
                    return;
                }
                it = s.in.front();
                s.in.pop_front();
                s.cv_in.notify_all();
                seq = s.seq++;
            }
            Result r;
            try {
                r.dets = m->detect(it.frame);
            } catch (const std::exception& e) {     // an NPU error ends the pipeline; next() returns END
                std::lock_guard<std::mutex> lk(s.mu);
                if (s.error.empty())
                    s.error = e.what();
                s.stop = true;
                s.ended++;
                s.cv_in.notify_all();
                s.cv_out.notify_all();
                return;
            }
            r.frame = it.frame;
            r.read_ms = it.read_ms;
            r.prep_ms = m->prep_ms;
            r.npu_ms = m->npu_ms;
            r.post_ms = m->post_ms;
            r.run_ms = m->run_us / 1000.0;
            r.t_cap = it.t;
            std::lock_guard<std::mutex> lk(s.mu);
            s.done[seq] = std::move(r);
            s.cv_out.notify_all();
        }
    }
};
