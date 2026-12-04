// rknn_yolo.hpp - YOLO on the RK3566 NPU with the RKNN C API (librknnrt 1.5.0), int8 outputs.
// The runtime returns raw int8 values (want_float = 0) and we de-quantize only the cells we need:
// value = (q - zero_point) * scale.  This saves ~10-14 ms per frame compared with float outputs (L05).
#pragma once

#include <opencv2/core.hpp>
#include <opencv2/imgproc.hpp>

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iterator>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>

#include "rknn_api.h"

struct Det {
    float x1, y1, x2, y2, score;
    int cls;
};

struct ModelSpec {
    std::string file;
    std::string kind;          // "v5" or "v8"
    bool sigmoid_in_model;     // v5 only
};

inline const std::map<std::string, ModelSpec>& model_zoo()
{
    static const std::map<std::string, ModelSpec> zoo = {
        {"yolov5s", {"models/yolov5s_relu_rk3566_i8.rknn", "v5", true}},
        {"yolov5s-demo", {"models/yolov5s_demo150_rk3566.rknn", "v5", false}},
        {"yolov8n", {"models/yolov8n_cut_rk3566_i8.rknn", "v8", false}},
    };
    return zoo;
}

inline double ms_since(std::chrono::steady_clock::time_point t)
{
    return std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t).count();
}

class RknnYolo {
public:
    float conf = 0.25f, iou = 0.45f;
    double prep_ms = 0, npu_ms = 0, post_ms = 0, run_us = 0;

    explicit RknnYolo(const std::string& name) : spec_(model_zoo().at(name))
    {
        std::ifstream f(spec_.file, std::ios::binary);
        if (!f)
            throw std::runtime_error("cannot open " + spec_.file + " (run from the app folder)");
        model_.assign(std::istreambuf_iterator<char>(f), std::istreambuf_iterator<char>());
        if (rknn_init(&ctx_, model_.data(), model_.size(), 0, nullptr) < 0)
            throw std::runtime_error("rknn_init failed (model format must be v4 for runtime 1.5.0)");
        try {
            query_tensors();
        } catch (...) {
            rknn_destroy(ctx_);
            throw;
        }
    }
    ~RknnYolo() { rknn_destroy(ctx_); }
    RknnYolo(const RknnYolo&) = delete;
    RknnYolo& operator=(const RknnYolo&) = delete;

    std::vector<Det> detect(const cv::Mat& bgr)
    {
        auto t0 = std::chrono::steady_clock::now();
        float scale = std::min(float(size_) / bgr.cols, float(size_) / bgr.rows);
        int nw = int(std::round(bgr.cols * scale)), nh = int(std::round(bgr.rows * scale));
        int px = (size_ - nw) / 2, py = (size_ - nh) / 2;
        cv::Mat resized, boxed;
        cv::resize(bgr, resized, cv::Size(nw, nh));
        cv::copyMakeBorder(resized, boxed, py, size_ - nh - py, px, size_ - nw - px, cv::BORDER_CONSTANT,
                           cv::Scalar(114, 114, 114));
        cv::cvtColor(boxed, rgb_, cv::COLOR_BGR2RGB);
        prep_ms = ms_since(t0);

        t0 = std::chrono::steady_clock::now();
        rknn_input in{};
        in.index = 0;
        in.type = RKNN_TENSOR_UINT8;
        in.fmt = RKNN_TENSOR_NHWC;
        in.size = rgb_.total() * 3;
        in.buf = rgb_.data;
        check(rknn_inputs_set(ctx_, 1, &in), "rknn_inputs_set");
        check(rknn_run(ctx_, nullptr), "rknn_run");
        std::vector<rknn_output> out(out_attr_.size());
        for (size_t i = 0; i < out.size(); i++) {
            out[i] = rknn_output{};
            out[i].index = i;
            out[i].want_float = 0;
        }
        check(rknn_outputs_get(ctx_, out.size(), out.data(), nullptr), "rknn_outputs_get");
        rknn_perf_run perf;
        if (rknn_query(ctx_, RKNN_QUERY_PERF_RUN, &perf, sizeof(perf)) == 0)
            run_us = perf.run_duration;
        npu_ms = ms_since(t0);

        t0 = std::chrono::steady_clock::now();
        std::vector<Det> dets = spec_.kind == "v5" ? decode_v5(out) : decode_v8(out);
        rknn_outputs_release(ctx_, out.size(), out.data());
        dets = nms(dets);
        for (auto& d : dets) {                     // undo the letterbox
            d.x1 = std::clamp((d.x1 - px) / scale, 0.f, float(bgr.cols - 1));
            d.x2 = std::clamp((d.x2 - px) / scale, 0.f, float(bgr.cols - 1));
            d.y1 = std::clamp((d.y1 - py) / scale, 0.f, float(bgr.rows - 1));
            d.y2 = std::clamp((d.y2 - py) / scale, 0.f, float(bgr.rows - 1));
        }
        post_ms = ms_since(t0);
        return dets;
    }

private:
    ModelSpec spec_;
    std::vector<char> model_;
    rknn_context ctx_ = 0;
    int size_ = 640;
    std::vector<rknn_tensor_attr> out_attr_;
    cv::Mat rgb_;

    static void check(int ret, const char* what)
    {
        if (ret < 0)
            throw std::runtime_error(std::string(what) + " failed: " + std::to_string(ret) + " (see dmesg for RKNPU errors)");
    }

    // The decoders read raw int8 NCHW buffers, so refuse any model that does not deliver exactly that.
    void query_tensors()
    {
        rknn_input_output_num io;
        check(rknn_query(ctx_, RKNN_QUERY_IN_OUT_NUM, &io, sizeof(io)), "rknn_query(IN_OUT_NUM)");
        rknn_tensor_attr in{};
        check(rknn_query(ctx_, RKNN_QUERY_INPUT_ATTR, &in, sizeof(in)), "rknn_query(INPUT_ATTR)");
        if (in.fmt != RKNN_TENSOR_NHWC || in.n_dims != 4 || in.dims[1] != in.dims[2] || in.dims[3] != 3)
            throw std::runtime_error(spec_.file + ": expected a 1xSxSx3 NHWC input");
        size_ = in.dims[1];                         // NHWC: 1 x 640 x 640 x 3
        const uint32_t want = spec_.kind == "v5" ? 3 : 6;
        if (io.n_output != want)
            throw std::runtime_error(spec_.file + ": " + spec_.kind + " decoder needs " + std::to_string(want) +
                                     " outputs, the model has " + std::to_string(io.n_output));
        for (uint32_t i = 0; i < io.n_output; i++) {
            rknn_tensor_attr a{};
            a.index = i;
            check(rknn_query(ctx_, RKNN_QUERY_OUTPUT_ATTR, &a, sizeof(a)), "rknn_query(OUTPUT_ATTR)");
            uint32_t ch = spec_.kind == "v5" ? 255 : (i % 2 == 0 ? 64 : 80);   // v8: DFL box, class logits
            if (a.type != RKNN_TENSOR_INT8 || a.fmt != RKNN_TENSOR_NCHW || a.n_dims != 4 || a.dims[1] != ch)
                throw std::runtime_error(spec_.file + ": output " + std::to_string(i) + " must be int8 NCHW (1, " +
                                         std::to_string(ch) + ", H, W)");
            out_attr_.push_back(a);
        }
    }

    static float sigmoid(float x) { return 1.f / (1.f + std::exp(-x)); }
    static float logit(float p) { return std::log(p / (1.f - p)); }
    static int8_t quant(float v, const rknn_tensor_attr& a)
    {
        return int8_t(std::clamp(std::round(v / a.scale + a.zp), -128.f, 127.f));
    }
    static float deq(int8_t q, const rknn_tensor_attr& a) { return (q - a.zp) * a.scale; }

    std::vector<Det> decode_v5(const std::vector<rknn_output>& out) const
    {
        static const float anchors[3][6] = {{10, 13, 16, 30, 33, 23},
                                            {30, 61, 62, 45, 59, 119},
                                            {116, 90, 156, 198, 373, 326}};
        const bool sig = !spec_.sigmoid_in_model;
        std::vector<Det> dets;
        for (int s = 0; s < 3; s++) {
            const auto& at = out_attr_[s];
            const int8_t* p = static_cast<const int8_t*>(out[s].buf);
            int h = at.dims[2], w = at.dims[3], hw = h * w, stride = size_ / h;
            int8_t thr = quant(sig ? logit(conf) : conf, at);
            auto val = [&](int c, int cell) {
                float v = deq(p[c * hw + cell], at);
                return sig ? sigmoid(v) : v;
            };
            for (int a = 0; a < 3; a++) {
                int base = a * 85;
                for (int cell = 0; cell < hw; cell++) {
                    if (p[(base + 4) * hw + cell] < thr)
                        continue;
                    int best = 0;
                    int8_t bq = p[(base + 5) * hw + cell];
                    for (int c = 1; c < 80; c++) {
                        int8_t q = p[(base + 5 + c) * hw + cell];
                        if (q > bq) {
                            bq = q;
                            best = c;
                        }
                    }
                    float score = val(base + 4, cell) * val(base + 5 + best, cell);
                    if (score < conf)
                        continue;
                    int y = cell / w, x = cell % w;
                    float cx = (val(base + 0, cell) * 2 - 0.5f + x) * stride;
                    float cy = (val(base + 1, cell) * 2 - 0.5f + y) * stride;
                    float bw = std::pow(val(base + 2, cell) * 2, 2) * anchors[s][a * 2];
                    float bh = std::pow(val(base + 3, cell) * 2, 2) * anchors[s][a * 2 + 1];
                    dets.push_back({cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2, score, best});
                }
            }
        }
        return dets;
    }

    std::vector<Det> decode_v8(const std::vector<rknn_output>& out) const
    {
        std::vector<Det> dets;
        for (size_t s = 0; s + 1 < out.size(); s += 2) {
            const auto& ab = out_attr_[s];
            const auto& ac = out_attr_[s + 1];
            const int8_t* box = static_cast<const int8_t*>(out[s].buf);
            const int8_t* cls = static_cast<const int8_t*>(out[s + 1].buf);
            int h = ac.dims[2], w = ac.dims[3], hw = h * w, nc = ac.dims[1], stride = size_ / h;
            int8_t thr = quant(logit(conf), ac);
            for (int cell = 0; cell < hw; cell++) {
                int best = 0;
                int8_t bq = cls[cell];
                for (int c = 1; c < nc; c++) {
                    int8_t q = cls[c * hw + cell];
                    if (q > bq) {
                        bq = q;
                        best = c;
                    }
                }
                if (bq < thr)
                    continue;
                float dist[4];
                for (int k = 0; k < 4; k++) {          // DFL: softmax over 16 bins, then expectation
                    float v[16], mx = -1e9f, sum = 0, e = 0;
                    for (int b = 0; b < 16; b++)
                        mx = std::max(mx, v[b] = deq(box[(k * 16 + b) * hw + cell], ab));
                    for (int b = 0; b < 16; b++) {
                        v[b] = std::exp(v[b] - mx);
                        sum += v[b];
                        e += v[b] * b;
                    }
                    dist[k] = e / sum;
                }
                float ax = cell % w + 0.5f, ay = cell / w + 0.5f;
                dets.push_back({(ax - dist[0]) * stride, (ay - dist[1]) * stride, (ax + dist[2]) * stride,
                                (ay + dist[3]) * stride, sigmoid(deq(bq, ac)), best});
            }
        }
        return dets;
    }

    std::vector<Det> nms(std::vector<Det> d) const
    {
        std::sort(d.begin(), d.end(), [](const Det& a, const Det& b) { return a.score > b.score; });
        std::vector<Det> keep;
        std::vector<bool> gone(d.size(), false);
        for (size_t i = 0; i < d.size(); i++) {
            if (gone[i])
                continue;
            keep.push_back(d[i]);
            float ai = (d[i].x2 - d[i].x1) * (d[i].y2 - d[i].y1);
            for (size_t j = i + 1; j < d.size(); j++) {
                if (gone[j] || d[j].cls != d[i].cls)
                    continue;
                float iw = std::min(d[i].x2, d[j].x2) - std::max(d[i].x1, d[j].x1);
                float ih = std::min(d[i].y2, d[j].y2) - std::max(d[i].y1, d[j].y1);
                if (iw <= 0 || ih <= 0)
                    continue;
                float inter = iw * ih, aj = (d[j].x2 - d[j].x1) * (d[j].y2 - d[j].y1);
                if (inter / (ai + aj - inter) > iou)
                    gone[j] = true;
            }
        }
        return keep;
    }
};
