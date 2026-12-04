"""Thin wrapper around RKNNLite (rknn_toolkit_lite2 1.5.2 on top of the board's librknnrt 1.5.0)."""
import atexit
import ctypes
import os
import sys
import threading
import time

from rknnlite.api import RKNNLite

_NOISE = (b"size_with_stride larger than model origin size",)


def _filter_fd(fd, pyname):
    getattr(sys, pyname).flush()
    original = os.dup(fd)
    setattr(sys, pyname, os.fdopen(os.dup(original), "w", buffering=1))
    r, w = os.pipe()
    os.dup2(w, fd)
    os.close(w)

    def pump():
        with os.fdopen(r, "rb") as src:
            for line in src:
                if not any(n in line for n in _NOISE):
                    os.write(original, line)

    threading.Thread(target=pump, daemon=True).start()


def quiet_runtime_warnings():
    """librknnrt 1.5.0 prints a harmless 'size_with_stride' warning (to stdout) for every output
    on every run, and RKNN_LOG_LEVEL does not change it through lite2. Route the C-level fds 1/2
    through a filter thread; Python's own sys.stdout/sys.stderr keep the original fds, so your
    prints and tracebacks never pass through the filter. Set CLAB_RKNN_WARN=1 to see everything."""
    if os.environ.get("CLAB_RKNN_WARN") == "1" or getattr(quiet_runtime_warnings, "done", False):
        return
    quiet_runtime_warnings.done = True
    _filter_fd(1, "stdout")
    _filter_fd(2, "stderr")
    try:   # C stdio would fully buffer a pipe; keep librknnrt's lines prompt and in order
        libc = ctypes.CDLL(None)
        libc.setvbuf(ctypes.c_void_p.in_dll(libc, "stdout"), None, 1, 0)   # 1 = _IOLBF
        atexit.register(lambda: (libc.fflush(None), time.sleep(0.05)))
    except (OSError, ValueError, AttributeError):
        pass


quiet_runtime_warnings()


def model_file_version(path):
    """Bytes 8..11 of an .rknn file hold its format version. Runtime 1.5.0 accepts <= 4."""
    with open(path, "rb") as f:
        head = f.read(12)
    if head[:4] != b"RKNN":
        raise ValueError("%s is not an RKNN file" % path)
    return int.from_bytes(head[8:12], "little")


class Npu:
    def __init__(self, model_path, verbose=False):
        model_path = str(model_path)
        version = model_file_version(model_path)
        if version > 4:
            raise RuntimeError("%s has RKNN format v%d; librknnrt 1.5.0 needs v4 or lower. "
                               "Rebuild it with rknn-toolkit2 1.5.0 (L06)." % (model_path, version))
        self.rknn = RKNNLite(verbose=verbose)
        if self.rknn.load_rknn(model_path) != 0:
            raise RuntimeError("load_rknn failed: " + model_path)
        if self.rknn.init_runtime() != 0:
            raise RuntimeError("init_runtime failed (check dmesg for RKNPU errors)")
        self.path = model_path

    def run(self, rgb):
        """rgb: HxWx3 uint8 RGB. The model normalizes (mean 0, std 255) on the NPU."""
        outs = self.rknn.inference(inputs=[rgb[None]])
        if not outs:
            raise RuntimeError("inference returned no outputs")
        return outs

    def close(self):
        if self.rknn is not None:
            self.rknn.release()
            self.rknn = None

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
