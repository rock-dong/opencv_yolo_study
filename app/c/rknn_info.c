/*
 * rknn_info.c - L05: talk to the NPU with the RKNN C API (librknnrt 1.5.0) and nothing else.
 *
 *   ./build/rknn_info models/yolov8n_cut_rk3566_i8.rknn [loops]
 *
 * 1. rknn_init      load the model into the runtime (the NPU driver allocates DMA memory)
 * 2. rknn_query     SDK/driver version, number of tensors, every tensor's shape, layout,
 *                   data type and quantization (zero point + scale), memory use
 * 3. rknn_inputs_set + rknn_run + rknn_outputs_get, timed two ways:
 *      want_float=1  the runtime de-quantizes every output to float32 on the CPU
 *      want_float=0  you get the raw int8 values and de-quantize only what you need
 *    RKNN_QUERY_PERF_RUN gives the pure NPU time of the last run.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#include "rknn_api.h"

#define CHECK(call)                                                        \
    do {                                                                   \
        int ret_ = (call);                                                 \
        if (ret_ < 0) {                                                    \
            fprintf(stderr, "%s failed: %d\n", #call, ret_);               \
            exit(1);                                                       \
        }                                                                  \
    } while (0)

static double now_ms(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec * 1000.0 + ts.tv_nsec / 1e6;
}

static void *read_file(const char *path, uint32_t *size)
{
    FILE *f = fopen(path, "rb");
    void *buf;
    long n;

    if (!f) {
        perror(path);
        exit(1);
    }
    fseek(f, 0, SEEK_END);
    n = ftell(f);
    fseek(f, 0, SEEK_SET);
    buf = malloc(n);
    if (!buf || fread(buf, 1, n, f) != (size_t)n) {
        fprintf(stderr, "cannot read %s\n", path);
        exit(1);
    }
    fclose(f);
    *size = (uint32_t)n;
    return buf;
}

static void print_attr(const char *kind, const rknn_tensor_attr *a)
{
    char dims[64] = "";
    uint32_t i;

    for (i = 0; i < a->n_dims; i++)
        snprintf(dims + strlen(dims), sizeof(dims) - strlen(dims), "%s%u", i ? "x" : "", a->dims[i]);
    printf("  %s[%u] %-40s dims=%-14s fmt=%-5s type=%-7s qnt=%-8s zp=%-4d scale=%.6f size=%u stride_size=%u\n",
           kind, a->index, a->name, dims, get_format_string(a->fmt), get_type_string(a->type),
           get_qnt_type_string(a->qnt_type), a->zp, a->scale, a->size, a->size_with_stride);
}

static int cmp_double(const void *a, const void *b)
{
    double x = *(const double *)a, y = *(const double *)b;
    return x < y ? -1 : x > y;
}

static void timing(rknn_context ctx, rknn_input *in, uint32_t n_out, int want_float, int loops)
{
    rknn_output *out = calloc(n_out, sizeof(*out));
    double *wall = calloc(loops, sizeof(double)), *npu = calloc(loops, sizeof(double));
    int i;
    uint32_t k;

    for (i = -3; i < loops; i++) {          /* 3 warm-up runs */
        double t0 = now_ms();
        rknn_perf_run perf;

        CHECK(rknn_inputs_set(ctx, 1, in));
        CHECK(rknn_run(ctx, NULL));
        for (k = 0; k < n_out; k++) {
            out[k].index = k;
            out[k].want_float = want_float;
        }
        CHECK(rknn_outputs_get(ctx, n_out, out, NULL));
        CHECK(rknn_outputs_release(ctx, n_out, out));
        if (i < 0)
            continue;
        wall[i] = now_ms() - t0;
        CHECK(rknn_query(ctx, RKNN_QUERY_PERF_RUN, &perf, sizeof(perf)));
        npu[i] = perf.run_duration / 1000.0;
    }
    qsort(wall, loops, sizeof(double), cmp_double);
    qsort(npu, loops, sizeof(double), cmp_double);
    printf("  want_float=%d  set+run+get median %.2f ms (p95 %.2f) | NPU run_duration median %.2f ms\n",
           want_float, wall[loops / 2], wall[loops * 95 / 100], npu[loops / 2]);
    free(out);
    free(wall);
    free(npu);
}

int main(int argc, char **argv)
{
    rknn_context ctx;
    rknn_sdk_version ver;
    rknn_input_output_num io;
    rknn_mem_size mem;
    rknn_tensor_attr in_attr;
    rknn_input in;
    uint32_t size, i;
    void *model;
    int loops = argc > 2 ? atoi(argv[2]) : 50;

    if (argc < 2) {
        fprintf(stderr, "usage: %s model.rknn [loops]\n", argv[0]);
        return 1;
    }
    model = read_file(argv[1], &size);
    printf("model %s (%u bytes, RKNN format v%u)\n", argv[1], size, ((uint32_t *)model)[2]);
    CHECK(rknn_init(&ctx, model, size, 0, NULL));

    CHECK(rknn_query(ctx, RKNN_QUERY_SDK_VERSION, &ver, sizeof(ver)));
    printf("runtime %s | driver %s\n", ver.api_version, ver.drv_version);
    CHECK(rknn_query(ctx, RKNN_QUERY_MEM_SIZE, &mem, sizeof(mem)));
    printf("memory: weights %.1f MB, internal %.1f MB, total DMA %.1f MB\n", mem.total_weight_size / 1048576.0,
           mem.total_internal_size / 1048576.0, mem.total_dma_allocated_size / 1048576.0);

    CHECK(rknn_query(ctx, RKNN_QUERY_IN_OUT_NUM, &io, sizeof(io)));
    printf("inputs %u, outputs %u\n", io.n_input, io.n_output);
    memset(&in_attr, 0, sizeof(in_attr));
    CHECK(rknn_query(ctx, RKNN_QUERY_INPUT_ATTR, &in_attr, sizeof(in_attr)));
    print_attr("in ", &in_attr);
    for (i = 0; i < io.n_output; i++) {
        rknn_tensor_attr a;

        memset(&a, 0, sizeof(a));
        a.index = i;
        CHECK(rknn_query(ctx, RKNN_QUERY_OUTPUT_ATTR, &a, sizeof(a)));
        print_attr("out", &a);
    }

    /* The app hands over plain RGB bytes in NHWC order; the runtime converts to the model's layout. */
    memset(&in, 0, sizeof(in));
    in.index = 0;
    in.type = RKNN_TENSOR_UINT8;
    in.fmt = RKNN_TENSOR_NHWC;
    in.size = in_attr.n_elems;
    in.buf = calloc(1, in.size);
    printf("timing %d runs (zero input):\n", loops);
    timing(ctx, &in, io.n_output, 1, loops);
    timing(ctx, &in, io.n_output, 0, loops);

    free(in.buf);
    rknn_destroy(ctx);
    free(model);
    return 0;
}
