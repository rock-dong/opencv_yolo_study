"""Threaded detection pipeline: reader thread -> N NPU worker threads -> caller (draw/show/record).

  reader     reads frames; for live sources it keeps only the newest frame (old ones are dropped,
             so latency stays low); for files it blocks so that every frame is processed.
  workers    each owns its own RKNN context (Detector) and does prepare + infer + post.
             RKNNLite releases the GIL while the NPU runs, so CPU work of one worker overlaps the
             NPU run of another. The RK3566 has one NPU core: 2 workers usually help, 3 rarely do.
  results    are handed back in frame order (a small re-order buffer). While nothing arrives,
             results() yields None twice a second, so the caller can show "waiting" or stop:
             a live stream that goes silent never ends by itself.
"""
import queue
import threading
import time

from common import Clock


class Pipeline:
    def __init__(self, reader, make_detector, workers=1, max_frames=0):
        self.reader, self.max_frames = reader, max_frames
        self.detectors = [make_detector() for _ in range(workers)]
        self.inq = queue.Queue(maxsize=1 if reader.live else 2 * workers)
        self.outq = queue.Queue()
        self.lock = threading.Lock()
        self.seq = 0
        self.stop = threading.Event()
        self.read_count = self.dropped = 0
        self.error = None
        self.threads = [threading.Thread(target=self._read, daemon=True)]
        self.threads += [threading.Thread(target=self._work, args=(d,), daemon=True) for d in self.detectors]

    def _put_latest(self, item):
        while True:
            try:
                self.inq.put_nowait(item)
                return
            except queue.Full:
                try:
                    self.inq.get_nowait()
                    self.dropped += 1
                except queue.Empty:
                    pass

    def _read(self):
        try:
            while not self.stop.is_set():
                if self.max_frames and self.read_count >= self.max_frames:
                    break
                t0 = time.perf_counter()
                try:
                    ok, frame = self.reader.read()
                except Exception as e:  # noqa: BLE001 - reported by the caller via .error
                    self.error = "%s: %s" % (type(e).__name__, e)
                    break
                if not ok:
                    break
                self.read_count += 1
                item = (frame, t0, (time.perf_counter() - t0) * 1000)
                if self.reader.live:
                    self._put_latest(item)
                else:
                    while not self.stop.is_set():
                        try:
                            self.inq.put(item, timeout=0.2)
                            break
                        except queue.Full:
                            pass
        finally:
            for _ in self.detectors:
                self._put_end()

    def _put_end(self):
        while True:
            try:
                self.inq.put(None, timeout=0.2)
                return
            except queue.Full:
                if self.reader.live:
                    try:
                        self.inq.get_nowait()
                    except queue.Empty:
                        pass

    def _work(self, det):
        while True:
            with self.lock:              # take a frame and its sequence number atomically
                item = self.inq.get()
                seq = self.seq
                self.seq += 1
            if item is None:
                self.outq.put((seq, None))
                return
            frame, t_cap, read_ms = item
            c = Clock()
            rgb, meta = det.prepare(frame)
            prep = c.lap()
            outs = det.infer(rgb)
            npu = c.lap()
            dets = det.post(outs, meta, frame.shape)
            post = c.lap()
            self.outq.put((seq, dict(frame=frame, dets=dets, t_cap=t_cap, read_ms=read_ms,
                                     prep_ms=prep, npu_ms=npu, post_ms=post)))

    def results(self):
        """Yield result dicts in frame order until the source ends or close() is called."""
        for t in self.threads:
            t.start()
        pending, nxt, ended = {}, 0, 0
        while ended < len(self.detectors):
            try:
                seq, res = self.outq.get(timeout=0.5)
            except queue.Empty:
                yield None
                continue
            pending[seq] = res
            while nxt in pending:
                res = pending.pop(nxt)
                nxt += 1
                if res is None:
                    ended += 1
                    continue
                res["latency_ms"] = (time.perf_counter() - res["t_cap"]) * 1000
                yield res

    def close(self):
        self.stop.set()
        for _ in self.detectors:              # wake idle workers
            try:
                self.inq.put_nowait(None)
            except queue.Full:
                pass
        reader = self.threads[0]
        if reader.is_alive():
            reader.join(timeout=1.0)
        if not reader.is_alive():
            self.reader.release()
        # else: the reader is blocked inside read() on a silent live source; it is a daemon
        # thread and goes away with the process (releasing it from here could crash GStreamer).
        for t, d in zip(self.threads[1:], self.detectors):
            t.join(timeout=2)
            if not t.is_alive():
                d.close()
