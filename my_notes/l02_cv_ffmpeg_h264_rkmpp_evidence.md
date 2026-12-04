# Evidence: OpenCV `CAP_FFMPEG` decodes H.264 with `h264_rkmpp` on the board

Related lab: L02 (Step 1, way 1 `cv-ffmpeg`; code comment in `app/py/video_bench.py`).
Checked: 2026-11-25 on the LubanCat-0W (`ssh cat@192.168.3.45`) and from WSL.

**Claim:** `cv2.VideoCapture(path, cv2.CAP_FFMPEG)` uses the Rockchip hardware decoder
`h264_rkmpp`, because it is libavcodec's *default* H.264 decoder on this image.
`CAP_FFMPEG` only selects the FFmpeg backend, not hardware or software, and OpenCV 4.2.0 has no
hardware-decode code.

## Summary

- **What:** on this board `cv2.VideoCapture(..., CAP_FFMPEG)` decodes H.264 on the VPU with `h264_rkmpp`.
- **Why:** the system `libavcodec58` is a Rockchip-patched FFmpeg 4.2.4 (`--enable-rkmpp --enable-librga`).
  Its `avcodec_find_decoder` prefers decoders marked hardware, so `h264_rkmpp` is the default H.264 decoder
  although the software `h264` is registered first. OpenCV 4.2.0 only calls `avcodec_find_decoder(H264)`
  (sections 2 and 3).
- **Proof:** the default run and the forced `video_codec;h264_rkmpp` run hold `/dev/mpp_service`,
  `/dev/rga` and `/dev/dri/card0`; the forced software `video_codec;h264` run holds none (section 2).
- **Switch to software:** `OPENCV_FFMPEG_CAPTURE_OPTIONS="video_codec;h264"`; it can also be set inside Python
  before `VideoCapture` (section 2). On stock FFmpeg (a PC) the same `CAP_FFMPEG` line decodes in software.
- **Where it came from:** the SDK ships `ubuntu/packages/arm64/ffmpeg/*.deb`. The rootfs build
  (`./build.sh ubuntu`, run on this WSL2 Ubuntu 20.04) installs them over the stock Ubuntu FFmpeg 4.2.7.
  Lab00 did not touch FFmpeg (section 7).
- **Risk:** the Rockchip FFmpeg libs are not held, so a blind `sudo apt upgrade` on the board brings
  back stock 4.2.7 without `h264_rkmpp`.
- **Not known:** where the rkmpp patch itself comes from, and whether RGA does the yuv420p conversion (section 8).

## 1. Structure (call chain)

```
cv2.VideoCapture(path, CAP_FFMPEG)         OpenCV videoio: cap_ffmpeg_impl.hpp
 -> libavformat                            demux 解封装 (mp4 -> packets)
 -> avcodec_find_decoder(H264)             Rockchip build prefers a HARDWARE decoder = h264_rkmpp
 -> h264_rkmpp                             FFmpeg wrapper 封装层: libavcodec/rkmppdec.c
 -> librockchip_mpp.so.1  (MPP / MPI)      Rockchip userspace media library
 -> /dev/mpp_service                       kernel: drivers/video/rockchip/mpp/
 -> rkvdec2                                VPU hardware (RK356x)
 -> yuv420p frame (normal memory)          /dev/rga and /dev/dri/card0 are open too
 -> OpenCV sws_scale, CPU                  yuv420p -> BGR24
 -> numpy array (1080, 1920, 3)
```

## 2. Board evidence

| Check | Result |
|---|---|
| `ldd $(python3 -c "import cv2;print(cv2.__file__)")` | `libavcodec.so.58`, `libavformat.so.58`, `libavutil.so.56`, `libswscale.so.5`, `librockchip_mpp.so.1`, `librga.so.2` |
| libavcodec own deps | `librockchip_mpp.so.1`, `librga.so.2`, `libdrm.so.2` |
| Names inside `libavcodec.so.58.54.100` | `h264_rkmpp`, `hevc_rkmpp`, `vp8_rkmpp`, `vp9_rkmpp`, `rkmpp_init_decoder`, `rkmpp_get_frame`, `rkmpp_convert_frame` |
| `ffmpeg -hide_banner -t 1 -i assets/test.mp4 -f null -` | `Stream #0:0 -> #0:0 (h264 (h264_rkmpp) -> wrapped_avframe (native))` = default decoder |
| `ffmpeg -h decoder=h264_rkmpp` | `General capabilities: delay avoidprobe hardware`, `Supported pixel formats: drm_prime yuv420p` |
| `ffmpeg -buildconf` | `--enable-rkmpp --enable-librga --enable-libdrm --enable-version3 --enable-gpl` |
| `cv2.getBuildInformation()` | FFMPEG YES, avcodec 58.54.100, avformat 58.29.100, swscale 5.5.100 |
| Packages | `python3-opencv 4.2.0+dfsg-5`, `ffmpeg/libavcodec58 7:4.2.4-1ubuntu0.1`, `librockchip-mpp1 1.5.0-1`, `librga2 2.2.0-1` |
| `ls -l /dev/mpp_service /dev/rga` | both exist (`/dev/mpp_service` is char device 242,0) |

### Control test: which decoder does OpenCV really use?

OpenCV 4.2.0 reads `OPENCV_FFMPEG_CAPTURE_OPTIONS` (`key;value|key;value`) and, if it holds
`video_codec`, picks the decoder by name. So we can force each decoder and look at what the
process opens while the capture is alive.

| Run | frames read | `/dev` fds held | thread names |
|---|---|---|---|
| default (variable not set) | 45 | `/dev/dri/card0`, `/dev/mpp_service`, `/dev/rga` | `mpp_dec_parser`, `mpp_dec_hal`, `python3` |
| `video_codec;h264_rkmpp` | 40 | same three | same |
| `video_codec;h264` (software) | 90 (script capped at 90) | none | `python3` only |

- Default = forced `h264_rkmpp`, so the default decoder is `h264_rkmpp`.
- Software run holds no MPP/RGA device, so the three `/dev` fds come from the rkmpp decoder.
- The rkmpp runs return only 38-47 of 240 frames. This is L02 "Trap 1": the old decode API drops frames, while
  `read()` still walks the whole file (see the L02 page, Step 2). It is not a test error.
- The `rga_api version 1.9.2_[1]` line is printed whenever `librga` loads (even by `ffprobe`).
  It does **not** prove RGA is used. The open `/dev/rga` fd does.

Probe script (save as `probe.py` in `~/claude-lab/app`, then run the three commands below):

```python
import cv2, os, glob
cap = cv2.VideoCapture(os.path.expanduser("~/claude-lab/app/assets/test.mp4"), cv2.CAP_FFMPEG)
n = 0
while True:
    ok, f = cap.read()
    if not ok:
        break
    n += 1
fds = []
for p in glob.glob("/proc/self/fd/*"):
    try: fds.append(os.readlink(p))
    except OSError: pass
names = set()
for p in glob.glob("/proc/self/task/*/comm"):
    try: names.add(open(p).read().strip())
    except OSError: pass
print("frames", n, "/dev fds:", sorted({x for x in fds if x.startswith("/dev/") and x != "/dev/null"}), "threads:", sorted(names))
```

```bash
python3 probe.py                                                        # default
OPENCV_FFMPEG_CAPTURE_OPTIONS="video_codec;h264_rkmpp" python3 probe.py # explicit rkmpp
OPENCV_FFMPEG_CAPTURE_OPTIONS="video_codec;h264" python3 probe.py       # software
```

### Why is `h264_rkmpp` the default?

Stock FFmpeg 4.2.4 `find_codec` (`libavcodec/allcodecs.c:864-882`) returns the **first** registered decoder
with the right codec id, so a PC decodes H.264 with software `h264`. On the board the registry order is
`['h264', 'h264_rkmpp']` (software first), yet `avcodec_find_decoder(H264)` returns `h264_rkmpp`.

The board's `avcodec_find_decoder` (address `0x189068` in `libavcodec.so.58.54.100`, read with
`aarch64-linux-gnu-objdump -d`) differs from stock. It remembers the first match but keeps scanning, and it
returns at once a decoder whose capabilities have bit 18, `AV_CODEC_CAP_HARDWARE` (`1 << 18` in `avcodec.h`).
The first hardware decoder in registry order wins. Results on the board:

| Decoder | capabilities | `avcodec_find_decoder(id)` returns |
|---|---|---|
| `h264` (software) | `0x3022` (no bit 18) | not chosen |
| `h264_rkmpp` | `0x60020` = `DELAY` (bit 5) + `AVOID_PROBING` (bit 17) + `HARDWARE` (bit 18) | `h264_rkmpp` |
| `hevc_rkmpp`, `vp8_rkmpp`, `vp9_rkmpp` | `0x60020` | themselves |
| `hevc_v4l2m2m`, `vp9_v4l2m2m` | `0x60020` | `hevc_rkmpp`, `vp9_rkmpp` (earlier in the registry) |
| `h263_v4l2m2m`, `mpeg1_v4l2m2m`, `vc1_v4l2m2m` | `0x60020` | themselves (no rkmpp decoder for these) |

`0x60020` matches `General capabilities: delay avoidprobe hardware` in section 2. Any caller of
`avcodec_find_decoder` (OpenCV, and the `ffmpeg` CLI in the `Stream #0:0` line above) gets hardware first on this image.

```python
import ctypes
lib = ctypes.CDLL("libavcodec.so.58")
lib.av_codec_iterate.restype = ctypes.c_void_p
lib.av_codec_iterate.argtypes = [ctypes.POINTER(ctypes.c_void_p)]
lib.av_codec_is_decoder.argtypes = [ctypes.c_void_p]
lib.avcodec_find_decoder.restype = ctypes.c_void_p
lib.avcodec_find_decoder.argtypes = [ctypes.c_int]
rd = lambda p, off: ctypes.cast(p + off, ctypes.POINTER(ctypes.c_int))[0]   # AVCodec: id at +20, capabilities at +24
nm = lambda p: ctypes.cast(p, ctypes.POINTER(ctypes.c_char_p))[0].decode()  # name at +0
it, dec = ctypes.c_void_p(None), []
while True:
    p = lib.av_codec_iterate(ctypes.byref(it))
    if not p:
        break
    if lib.av_codec_is_decoder(p):
        dec.append((nm(p), rd(p, 20), rd(p, 24)))
print("H.264 decoders, registry order:", [n for n, i, c in dec if i == 27])
print("avcodec_find_decoder(H264)    ->", nm(lib.avcodec_find_decoder(27)))
print("h264 caps = 0x%x" % [c for n, i, c in dec if n == "h264"][0])
for n, i, c in dec:
    if c & (1 << 18):      # AV_CODEC_CAP_HARDWARE
        print("%-14s id=%-4d caps=0x%x -> avcodec_find_decoder returns %s" % (n, i, c, nm(lib.avcodec_find_decoder(i))))
```

### Switching to software decode

```python
import os
os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "video_codec;h264"   # read when the capture opens, so set it before VideoCapture
cap = cv2.VideoCapture(src, cv2.CAP_FFMPEG)
```

- Set inside Python after `import cv2` this worked: 240 of 240 frames and no `/dev` fd, while the default run in
  the same test held the three hardware devices (42 frames, within the 38-47 frames returned above).
- There is no `cv2` argument for it in 4.2.0 (section 3), and no environment variable in `libavcodec` turns the
  hardware preference off (the only rkmpp one found is `FFMPEG_RKMPP_LOG_FPS`, a logging switch).
- The `ffmpeg` CLI forces software with `-c:v h264` (what the `ffmpeg-pipe-sw` way in `video_bench.py` does).
- Software decode costs much more CPU: the `ffmpeg-pipe-sw` line shows 271% of one core.

## 3. OpenCV 4.2.0 source (upstream tag `4.2.0`, `modules/videoio/src/cap_ffmpeg_impl.hpp`)

| Line | What |
|---|---|
| 911 | `getenv("OPENCV_FFMPEG_CAPTURE_OPTIONS")`, parsed with `av_dict_parse_string(&dict, options, ";", "|", 0)` |
| 934 | `avformat_open_input(...)` |
| 981-984 | no `video_codec` key -> `avcodec_find_decoder(enc->codec_id)`; else `avcodec_find_decoder_by_name(...)` |
| 988 | `avcodec_open2(enc, codec, NULL)` |
| 1209 | `avcodec_decode_video2(...)` |
| 1281-1286 | `sws_getCachedContext(... pix_fmt -> AV_PIX_FMT_BGR24, SWS_BICUBIC ...)` = BGR conversion on the CPU |

No `hwaccel` / `HW_ACCEL` string exists in this file: OpenCV 4.2.0 has no hardware-decode switch
(it was added in much later releases). On the board `cv2` has no `CAP_PROP_HW_ACCELERATION`, `CAP_PROP_HW_DEVICE`
or `VIDEO_ACCELERATION_ANY` attribute either. The Ubuntu package is `4.2.0+dfsg-5`, so line numbers may differ by a few lines.

## 4. FFmpeg mainline `libavcodec/rkmppdec.c` (fetched from `master`, 582 lines)

| Line | What |
|---|---|
| 162 | `rkmpp_init_decoder` sets `avctx->pix_fmt = AV_PIX_FMT_DRM_PRIME` |
| 190, 198 | `mpp_create(&decoder->ctx, &decoder->mpi)`, `mpp_init(decoder->ctx, MPP_CTX_DEC, codectype)` |
| 229 | `MPP_DEC_SET_EXT_BUF_GROUP` (external buffer group) |
| 263, 314, 482 | `rkmpp_send_packet`, `rkmpp_retrieve_frame`, `rkmpp_receive_frame` |
| 344 | `MPP_DEC_SET_INFO_CHANGE_READY` (the "info change" log line on the board) |
| 579 | `RKMPP_DEC(h264, AV_CODEC_ID_H264, "h264_mp4toannexb")`: a bitstream filter 码流过滤器 runs before MPP |

- `configure`: `--enable-rkmpp` (line 367), `h264_rkmpp_decoder_deps="rkmpp"`, `h264_rkmpp_decoder_select="h264_mp4toannexb_bsf"` (lines 3641-3642).
- `Changelog`: "Rockchip MPP hardware decoding" is listed under **version 3.4**.
- Mainline `configure` has **no** `librga` / `rkrga` option.

## 5. Rockchip documents

- MPP developer guide (EN): https://github.com/rockchip-linux/mpp/blob/develop/doc/Rockchip_Developer_Guide_MPP_EN.md
  (`..._CN.md` in the same folder). Useful sections: 1.2 System framework (hardware, kernel driver,
  MPP, OS, application layers), 2.1 Interface structure overview, 3.1 Decoder data flow
  (`decode_put_packet`, `decode_get_frame`), 3.3.2 Image memory allocation.
- MPP design notes: https://github.com/rockchip-linux/mpp/tree/develop/doc/design
  (`1.mpp_design.txt`, `2.kernel_driver.txt`, `3.mpp_buffer.txt`, `4.mpp_task.txt`).
- FFmpeg wrapper source: https://github.com/FFmpeg/FFmpeg/blob/master/libavcodec/rkmppdec.c
- FFmpeg hardware overview (has a "RockChip MPP" row): https://trac.ffmpeg.org/wiki/HWAccelIntro
- OpenCV source: https://github.com/opencv/opencv/blob/4.2.0/modules/videoio/src/cap_ffmpeg_impl.hpp

## 6. Kernel side (WSL `~/LubanCat_SDK/kernel`)

- `drivers/video/rockchip/mpp/mpp_service.c:28` `MPP_SERVICE_NAME "mpp_service"`; `:395` compatible `rockchip,mpp-service`.
- `drivers/video/rockchip/mpp/mpp_rkvdec2.c:1150` compatible `rockchip,rkv-decoder-v2`.
- `arch/arm64/boot/dts/rockchip/rk3568.dtsi:321` `rockchip,mpp-service`; `:1571` `rockchip,rkv-decoder-rk3568`, `rockchip,rkv-decoder-v2`.
- `rk3566.dtsi:6` includes `rk3568.dtsi`, so the RK3566 board uses the same nodes.

## 7. Where the Rockchip FFmpeg on the board came from

Chain: SDK `.deb` files -> rootfs build on WSL2 -> `ubuntu-xfce-rootfs.img` -> board. Lab00 is not involved.

**Built on this WSL2 host**

- WSL: Ubuntu 20.04.6 LTS, x86_64, kernel `6.18.58.1-microsoft-standard-WSL2`.
- `./build.sh ubuntu` runs `ubuntu/mk-ubuntu-rootfs.sh`. The arm64 commands run on x86_64 through
  `qemu-aarch64-static` and `sudo chroot` 隔离根目录 (script lines 167-176).
- `~/LubanCat_SDK/host-rootfs.log` starts on 2026-10-20 20:49 by downloading `ubuntu-base-20.04.5-base-arm64.tar.gz`
  from cdimage.ubuntu.com, and ends with `Rootfs Image: ubuntu-xfce-rootfs.img` and `Running build_rootfs succeeded`.
- Result: `ubuntu/ubuntu-xfce-rootfs.img` (3.7 GB, root-owned). `rockdev/rootfs.img` points to it, and
  `rockdev/update.img` was packed on 2026-10-20 at 21:52.
- Same content on the board: `/etc/build-release` read from the `.img` with `debugfs` (no mount) and on the board
  are both `lubancat-rk3566-ubuntu20.04-xfce-20261020`. `libavcodec.so.58.54.100` has one md5,
  `a19665021ddf60db53d70437e80ea9ff`, in the WSL tree `ubuntu/binary/`, in the SDK `.deb`, and on the board.

**How the script installs it (`ubuntu/mk-ubuntu-rootfs.sh`)**

| Line | What |
|---|---|
| 126-127 | copy `ubuntu/packages/arm64/*` into the chroot as `/packages` |
| 203 | `APT_INSTALL="apt-get install -fy --allow-downgrades"` |
| 231, 236, 237 | `/packages/rga2/*.deb` (librga 2.2.0-1), `/packages/mpp/*` (librockchip-mpp 1.5.0-1), `/packages/gst-rkmpp/*.deb` |
| 298-300 | only for targets gnome / xfce / gnome-full / xfce-full: `${APT_INSTALL} ffmpeg` (stock), then `${APT_INSTALL} /packages/ffmpeg/*.deb` (Rockchip build) |
| 337 | `rm -rf /packages/`, so `/packages` does not exist on the board |

`ubuntu/packages/arm64/ffmpeg/` holds `ffmpeg`, `libavcodec58`, `libavformat58`, `libavutil56`, `libswscale5`,
`libavfilter7`, `libavdevice58`, `libavresample4`, `libpostproc55`, `libswresample3` and their `-dev` packages
(plus `-dbgsym.ddeb`), all version `7:4.2.4-1ubuntu0.1`. The `.deb` control file still says
Package `libavcodec58`, Maintainer "Ubuntu Developers": the same name and version as Ubuntu's own 4.2.4 package.

**What the board's apt log shows (2026-10-20: `/var/log/apt/history.log.1.gz`, `/var/log/dpkg.log.1`)**

1. Earlier steps install stock Ubuntu `libavcodec58` and `ffmpeg` `7:4.2.7-0ubuntu0.1` as automatic dependencies.
2. Then `/packages/rga2/*.deb` and `/packages/mpp/*` (Rockchip packages; maintainers are at rock-chips.com).
3. At 21:11:09: `apt-get install -fy --allow-downgrades /packages/ffmpeg/ffmpeg_4.2.4-1ubuntu0.1_arm64.deb ...`.
   The log lists `Downgrade: libavcodec58, libavformat58, libavutil56, libswscale5, libavfilter7, libavdevice58,
   libavresample4, libpostproc55, libswresample3, ffmpeg (7:4.2.7-0ubuntu0.1 -> 7:4.2.4-1ubuntu0.1)`.
4. `libavcodec.so.58.54.100` has mtime 2020-07-16 (the date of the 4.2.4-1ubuntu0.1 changelog entry), and
   `dpkg -V libavcodec58` is clean: the files are unchanged since install.

**Lab00 and later (apt logs, 2026-11)**

- 11-23 18:09 `apt install python3-opencv`; 11-24 09:55 `apt-get install -y python3-pyqt5 cmake qtbase5-dev libopencv-dev`.
- `dpkg.log` has no `ffmpeg` or `libavcodec58` line in November: lab00 did not touch FFmpeg.
- `libopencv-videoio4.2` (stock OpenCV 4.2.0+dfsg-5) only needs `libavcodec58 (>= 7:4.0)`, `libavformat58 (>= 7:4.2)`,
  `libavutil56 (>= 7:4.0)`, `libswscale5 (>= 7:4.0)`, so it links to the Rockchip libs that are already installed.
  "OpenCV + h264_rkmpp" = stock OpenCV from lab00 + Rockchip FFmpeg from the rootfs build.

**Upgrade risk**

- `apt-cache policy libavcodec58`: installed `7:4.2.4-1ubuntu0.1`, candidate `7:4.2.7-0ubuntu0.1` (ustc mirror, focal-updates/security).
- `apt-mark showhold` lists only `linux-image-4.19.232`, `linux-headers-4.19.232`, the `xserver-*` packages and
  `ubuntu-pro-esm-*`. FFmpeg is not held, so a blind `sudo apt upgrade` replaces the Rockchip build with stock
  4.2.7 (no `h264_rkmpp`). The L00 tip and TEACHER_GUIDE section 3 already warn about this.

## 8. Caveats and not verified

- The board's FFmpeg is **not** mainline: its build has `--enable-librga`, and it advertises
  `drm_prime yuv420p`. Mainline sets only `AV_PIX_FMT_DRM_PRIME`. Use the mainline file for the
  structure, not for the exact behaviour. The `.deb` origin is known (section 7), but the source of
  the rkmpp patch itself was not found: the package keeps the Ubuntu name and maintainer.
- "`avcodec_find_decoder` prefers HARDWARE decoders" is my reading of the aarch64 disassembly (compared with
  FFmpeg `n4.2.4` `allcodecs.c`). The runtime results for every hardware decoder agree with it.
- "RGA converts the decoder output to yuv420p" is an inference (symbol `rkmpp_convert_frame`, and
  `/dev/rga` is open only while the rkmpp decoder runs). It was not read from source.
- The Rockchip wiki named in the MPP readme (`opensource.rock-chips.com/wiki_Mpp`) did not resolve
  from WSL, and `docs.opencv.org/4.2.0/...videoio_overview.html` returned 403, so neither was used.
- Mainline line numbers are from `master` on 2026-11-25 and can drift.
- How `update.img` / `rootfs.img` was flashed to the board was not checked. Only the contents were
  compared (the build-release string and the libavcodec md5).
