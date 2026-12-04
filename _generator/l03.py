from lib import *


def _lay(f, x, y, w, h, title, lines, kind, **kw):
    """Box in the colour-blind friendly style: own brightness + a tag (APP, LIB, KERNEL, HW) on the top border."""
    stroke, fill, tc, lc = LAYER[kind][:4]
    kw.setdefault('sw', 3)
    f.box(x, y, w, h, title, lines, stroke, fill, tcolor=tc, lcolor=lc, center=True, **kw)
    layer_tag(f, x + w - tag_width(kind) - 8, y - 9.5, kind)


def _layer_key(f, x, y):
    """Legend items (swatch, tag, name) for the four layers. Returns the x where the next item can start."""
    for kind in ('app', 'lib', 'kernel', 'hw'):
        stroke, fill = LAYER[kind][:2]
        f.rect(x, y - 10, 28, 20, stroke, fill, 4, 3)
        x += 36
        x += layer_tag(f, x, y - 9.5, kind) + 6
        f.text(x, y + 4.5, LAYER[kind][5], 12.5, INK)
        x += tw(LAYER[kind][5], 12.5) + 24
    return x


def figure():
    f = Fig('l03', 636, 'Two cameras, two kernel paths, four readers',
            'OV8858 sends RAW Bayer frames over MIPI (1) to the csi2-dphy receiver and the rkisp ISP, which demosaics, scales and '
            'writes NV12 into the buffers of /dev/video0 (2). The ISP sends 3A statistics to rkaiq_3A.service (3), which sets sensor '
            'exposure and gain over I2C and the ISP parameters (4). Readers (5): v4l2-ctl pipe with 4 buffers at 30 fps, GStreamer '
            'v4l2src with 2 buffers at 20 fps, OpenCV CAP_V4L2 on kernel 32 only. The USB camera goes through uvcvideo to /dev/video9, '
            'single-planar on both kernels. A zoom on rkisp shows the 14 core image modules (DPCC to CSM), then the output stage: dual-crop (off by default) and the resizer, which shrinks the whole 1632x1224 view to the requested size without cropping, then the NV12 frame. Each box is tagged APP (your program), LIB (library or service), KERNEL or HW (hardware).')
    f.text(10, 22, 'MIPI camera on CSI0', 13, INK, 700)
    _lay(f, 10, 40, 140, 90, 'OV8858 sensor', ['8 MP, RAW Bayer', 'mode 1632 × 1224'], 'hw')
    f.arrow([(150, 85), (200, 85)], 'data', n=1, at=(175, 60), label='MIPI', lpos=(175, 108))
    _lay(f, 200, 40, 130, 90, 'csi2-dphy', ['MIPI receiver'], 'hw')
    f.arrow([(330, 85), (380, 85)], 'data')
    _lay(f, 380, 40, 170, 90, 'rkisp (ISP)', ['demosaic, 3A statistics', 'scaler → NV12'], 'hw')
    f.arrow([(550, 85), (600, 85)], 'data', n=2, at=(575, 60))
    _lay(f, 600, 40, 170, 90, '/dev/video0', ['rkisp_mainpath', '#31: MPLANE only', '#32: + single-planar'], 'kernel', mono=True)
    for y, (t, ln, k) in zip((14, 74, 134), [('v4l2-ctl pipe ✓', '4 buffers · 30 fps', 'app'), ('GStreamer v4l2src', '2 buffers · 20 fps', 'lib'),
                                            ('cv2 CAP_V4L2', '#32 only · 30 fps', 'app')]):
        f.arrow([(770, 85), (795, 85), (795, y + 25), (820, y + 25)], 'data', r=6)
        _lay(f, 820, y, 170, 50, t, [ln], k, tsize=13.5, lsize=12)
    f.badge(795, 200, 5)
    f.text(812, 205, 'your program reads', 12, INK, 700)
    _lay(f, 380, 186, 170, 64, 'rkaiq_3A.service', ['exposure, gain,', 'white balance'], 'lib')
    f.arrow([(440, 130), (440, 186)], 'hw', n=3, at=(416, 158))
    f.text(404, 162, 'statistics', 12, INK, 700, 'end', halo=True)
    f.arrow([(500, 186), (500, 130)], 'call', n=4, at=(524, 158))
    f.text(540, 162, 'ISP params', 12, INK, 700, 'start', halo=True)
    f.arrow([(380, 230), (80, 230), (80, 130)], 'call', label='exposure + gain (I²C)', lpos=(230, 222), lcolor=INK)
    f.text(465, 272, 'repeats every frame: the first frames are dark until it settles', 12, INK, 700, 'middle')

    f.line(10, 290, 990, 290, '#e2e8f0', 1.5, '3 4')
    # zoom into the rkisp box: the core modules (slide 7 list), then the output stage with the crop and resizer units
    f.text(10, 314, 'Inside rkisp (zoom): the core image modules, then an output stage that can crop and resize', 13, INK, 700)
    stages = [(10, 140, 'RAW Bayer', ['1632 × 1224', 'from the sensor']),
              (174, 300, 'ISP core: 14 modules ON', ['DPCC · BLS · LSC · AWB gain · Debayer', 'CCM · Gamma · BAYNR · BAY3D · YNR', 'CNR · Sharp · DHAZ · CSM']),
              (498, 120, 'dual-crop', ['off by default', 'full window']),
              (642, 160, 'resizer (RSZ)', ['1632×1224 → 1280×960', 'whole view, no crop']),
              (826, 164, 'NV12 frame', ['1280 × 960', 'in /dev/video0'])]
    for i, (x, w, t, ln) in enumerate(stages):
        _lay(f, x, 330, w, 76, t, ln, 'hw', **({'sw': 5} if i == 3 else {}))
        if i < 4:
            f.arrow([(x + w, 368), (stages[i + 1][0], 368)], 'data', r=2)
    f.badge(648, 330, 'Q3', BLACK)
    f.line(498, 418, 802, 418, INK, 2)
    f.line(498, 413, 498, 418, INK, 2)
    f.line(802, 413, 802, 418, INK, 2)
    f.text(650, 435, 'output stage: after the core, before the memory write', 12, INK, 700, 'middle')
    f.text(500, 462, 'Question 3: the resizer shrinks the whole picture; it does not cut a corner out. The sensor still runs its 1632 × 1224 mode.',
           12, INK, 700, 'middle')

    f.line(10, 484, 990, 484, '#e2e8f0', 1.5, '3 4')
    f.text(10, 508, 'USB camera', 13, INK, 700)
    _lay(f, 10, 528, 140, 56, 'EagleEye USB', ['camera, own ISP'], 'hw')
    f.arrow([(150, 556), (200, 556)], 'data', label='USB', lpos=(175, 547))
    _lay(f, 200, 528, 130, 56, 'uvcvideo', ['kernel driver'], 'kernel')
    f.arrow([(330, 556), (600, 556)], 'data')
    _lay(f, 600, 524, 170, 64, '/dev/video9', ['YUYV / MJPG / NV12', 'single-planar'], 'kernel', mono=True, lsize=12)
    f.arrow([(770, 556), (820, 556)], 'data')
    _lay(f, 820, 531, 170, 50, 'cv2 CAP_V4L2 ✓', ['both kernels · 30 fps'], 'app', tsize=13.5, lsize=12)
    x = _layer_key(f, 14, 610)
    f.legend(x, 610, [('arrow', 'data', 'frames'), ('arrow', 'hw', 'statistics'), ('arrow', 'call', 'settings')], gap=22)
    return f.html()


def figure_gst():
    f = Fig('l03b', 612, 'Where GStreamer sits: elements, plugins, libraries, kernel, hardware',
            'Two example pipelines on this board. Camera: v4l2src (plugin video4linux2) reads /dev/videoN through libv4l2 and the kernel V4L2 ioctls '
            'from the ISP and gives raw NV12 to appsink. MP4 file: filesrc, qtdemux (isomp4), h264parse (videoparsersbad), mppvideodec '
            '(rockchipmpp) and appsink. qtdemux and h264parse are GStreamer\'s own code; the gst-libav plugin that wraps FFmpeg is not installed. '
            'mppvideodec calls librockchip_mpp (kernel /dev/mpp_service, the VPU) and librga (/dev/rga) directly. '
            'OpenCV is only the application on top: it builds the pipeline and reads frames from appsink. '
            'Each box is tagged APP, LIB, KERNEL or HW. The GStreamer core 1.18.5 is a Debian package; the elements are plugins loaded at run time: '
            'the parsers and appsink come from Ubuntu plugin packages 1.16.3, mppvideodec from Rockchip\'s package gstreamer1.0-rockchip1. '
            'A plugin is a shared library in the plugin folder that registers its elements; the core caches the list and loads the library when a pipeline needs it.')
    f.text(14, 22, 'Camera (this lab)', 13, INK, 700)
    f.text(330, 22, 'MP4 file → YOLO (L02). UDP and RTSP only change the first elements', 13, INK, 700)
    f.line(311, 8, 311, 606, '#cbd5e1', 1.5, '3 4')

    _lay(f, 14, 38, 278, 50, 'gst-launch-1.0 or OpenCV', ['builds the pipeline, reads from appsink'], 'app')
    _lay(f, 330, 38, 654, 50, 'OpenCV: cv2.VideoCapture(pipeline, CAP_GSTREAMER)', ['py/sources.py builds the pipeline string and reads NV12 frames from appsink'], 'app')

    # one panel per pipeline; the elements are plugins loaded by libgstreamer
    for x, w, sub in ((6, 296, None), (318, 676, 'Debian package. Pads link the elements; in/out = caps (media type)')):
        f.rect(x, 108, w, 192, LAYER['lib'][0], LIGHT[BROWN], 11, 2, '8 5')
        f.text(x + 10, 127, 'GStreamer core 1.18.5', 13, INK, 700)
        if sub:
            f.text(x + 170, 127, sub, 11.5, MUTED)
    EY, EH = 156, 92
    els1 = [(14, 140, 'v4l2src', ['video4linux2', 'in: /dev/videoN', 'out: x-raw NV12']), (180, 110, 'appsink', ['app', 'in: any caps', 'to your code'])]
    els2 = [(330, 92, 'filesrc', ['coreelements', 'in: a file', 'out: bytes']), (444, 108, 'qtdemux', ['isomp4', 'in: quicktime', 'out: x-h264']),
            (574, 120, 'h264parse', ['videoparsersbad', 'in: x-h264', 'out: x-h264 (AU)']),
            (716, 134, 'mppvideodec', ['rockchipmpp', 'in: x-h264', 'out: x-raw NV12', 'sys mem or DMABuf']), (872, 110, 'appsink', ['app', 'in: any caps', 'to your code'])]
    for x, w, t, ln in els1 + els2:
        _lay(f, x, EY, w, EH, t, ln, 'lib', lsize=11.5)
    f.arrow([(154, 202), (180, 202)], 'data', r=2)
    for (x0, w0, *_), (x1, *_r) in zip(els2, els2[1:]):
        f.arrow([(x0 + w0, 202), (x1, 202)], 'data', r=2)
    f.arrow([(235, EY), (235, 88)], 'data', label='frames', lcolor=INK)
    f.arrow([(927, EY), (927, 88)], 'data', label='frames', lcolor=INK)
    # where each plugin comes from (a bracket under its elements)
    def origin(x0, x1, lines, dash=None, sw=2):
        f.line(x0, 258, x1, 258, INK, sw, dash)
        f.line(x0, 253, x0, 258, INK, sw)
        f.line(x1, 253, x1, 258, INK, sw)
        for i, ln in enumerate(lines):
            f.text((x0 + x1) / 2, 275 + i * 15, ln, 12, INK, 700, 'middle')
    origin(14, 290, ['Ubuntu plugins 1.16.3'])
    origin(330, 694, ['Ubuntu plugins 1.16.3: GStreamer\'s own parsers, no FFmpeg'])
    origin(716, 850, ['Rockchip plugin'], '6 3', 3)
    origin(872, 982, ['Ubuntu 1.16.3'])

    LY, KY, HY, BH = 330, 416, 502, 56
    # camera stack
    _lay(f, 14, LY, 140, BH, 'libv4l2', ['linked by v4l2src'], 'lib')
    _lay(f, 14, KY, 140, BH, '/dev/video0', ['rkisp_mainpath'], 'kernel', mono=True)
    _lay(f, 14, HY, 140, BH, 'ISP', ['sensor → NV12'], 'hw')
    f.arrow([(84, EY + EH), (84, LY)], 'call')
    f.arrow([(84, LY + BH), (84, KY)], 'call', label='ioctl', lpos=(74, KY - 11), lanchor='end', lcolor=INK)
    f.arrow([(84, KY + BH), (84, HY)], 'hw')
    # decoder stack
    _lay(f, 330, LY, 284, BH + 6, 'FFmpeg: not used by GStreamer', ['libavformat + libavcodec (h264_rkmpp)', 'OpenCV\'s own route, L02 Step 2'], 'lib', dash='7 4', lsize=12)
    f.arrow([(614, LY + 31), (636, LY + 31)], 'hw', r=2)
    _lay(f, 636, LY, 140, BH, 'librockchip_mpp', ['for mppvideodec'], 'lib', tsize=12.5)
    _lay(f, 800, LY, 140, BH, 'librga', ['for mppvideodec'], 'lib')
    _lay(f, 636, KY, 140, BH, '/dev/mpp_service', ['MPP kernel driver'], 'kernel', mono=True, tsize=12)
    _lay(f, 800, KY, 140, BH, '/dev/rga', ['RGA kernel driver'], 'kernel', mono=True)
    _lay(f, 636, HY, 140, BH, 'VPU', ['H.264 decode'], 'hw')
    _lay(f, 800, HY, 140, BH, 'RGA', ['scale, colour'], 'hw')
    f.arrow([(725, EY + EH), (725, LY)], 'call')
    f.arrow([(840, EY + EH), (840, LY)], 'call')
    for x in (706, 870):
        f.arrow([(x, LY + BH), (x, KY)], 'call', label='ioctl', lpos=(x - 10, KY - 11), lanchor='end', lcolor=INK)
        f.arrow([(x, KY + BH), (x, HY)], 'hw')

    # how a plugin gets in
    f.rect(330, KY - 10, 284, 152, INK, WHITE, 9, 2, '7 4')
    f.text(342, KY + 8, 'How mppvideodec gets in: a plugin', 12.5, INK, 700)
    steps = [('Package gstreamer1.0-rockchip1 puts', 'libgstrockchipmpp.so in the folder'),
             ('It exports a register function that', 'calls gst_element_register()'),
             ('The core scans the folder once and', 'caches it: registry.aarch64.bin'),
             ('A pipeline needs the element: the', 'core loads it, it opens librockchip_mpp')]
    for i, (a, b) in enumerate(steps):
        yy = KY + 30 + i * 28
        f.badge(352, yy + 7, i + 1)
        f.text(372, yy + 5, a, 11.5, INK)
        f.text(372, yy + 19, b, 11.5, MUTED)

    x = _layer_key(f, 14, 590)
    f.legend(x, 590, [('arrow', 'call', 'calls'), ('arrow', 'data', 'frames'), ('arrow', 'hw', 'chip link')], gap=16)
    return f.html()


FIGURE_GST = figure_gst()
FIGURE = figure()


LAB = dict(
    num=3, file='L03_cameras.html', title='Cameras: OV8858 through the ISP, and a USB camera',
    zh='摄像头：OV8858（经 ISP）与 USB 摄像头，三种读取方式对比',
    goal=P('Read live frames from both cameras into OpenCV, on the stock kernel <code>#31</code> and on the patched kernel <code>#32</code>. '
           'Measure first-frame time and frame rate for every backend and explain why GStreamer gets 20 fps where v4l2-ctl gets 30.'),
    outline=['Two camera types: MIPI sensor + Rockchip ISP (rkisp) vs USB Video Class (uvcvideo)',
             'Multi-planar vs single-planar V4L2, and what kernel #32 changed',
             'Three backends for the OV8858: v4l2-ctl pipe, GStreamer v4l2src, cv2.CAP_V4L2',
             'Buffer count: why 2 buffers cost a third of the frames',
             '3A warm-up: the first frames are dark'],
    background=(
        READ('Numbers 1 to 5 follow one OV8858 frame from the sensor to your program. Numbers 3 and 4 repeat on every frame. Each box has a tag (APP, LIB, KERNEL, HW) and its own brightness, so the colours are not needed.'),
        FIGURE,
        TABLE(['Reader', 'API', 'Works on', 'Frames/s here', 'Notes'],
              [['<code>v4l2-ctl --stream-mmap=4 --stream-to=-</code> pipe', 'MPLANE, 4 buffers', '#31 + #32', '30', 'course default for rkisp (<code>py/sources.py</code>)'],
               ['GStreamer <code>v4l2src</code>', 'MPLANE, 2 buffers', '#31 + #32', '20', 'REQBUFS count=2 → the ISP drops frames'],
               ['<code>cv2.VideoCapture(dev, CAP_V4L2)</code>', 'single-planar', '#32 only', '30', 'OpenCV 4.2 has no multi-planar support'],
               ['USB camera, <code>CAP_V4L2</code>', 'single-planar', '#31 + #32', '30', '640×480 here']]),
        P('The ISP scales: asking <code>/dev/video0</code> for 1280×960 gives a full-view, downscaled image (4:3 like the sensor\'s 1632×1224 mode), not a crop. '
          'The camera-driver course (claude_camera_labs, L09/L10) explains the whole path; here we only consume frames.'),
        BOX('tip', 'Why does GStreamer get only 20 fps?',
            P('<code>v4l2src</code> asks the driver for only 2 buffers (<code>REQBUFS count=2</code>, hands-on step 2 shows it with strace). '
              'While your program holds one and the ISP writes the other, the next frame has no free buffer, so the ISP drops it. '
              '<code>v4l2-ctl</code> asks for 4 and keeps 30 fps. <code>framerate=30/1</code>, <code>io-mode=dmabuf</code> and more appsink buffers did not change it.')),
        READ('The figure shows where GStreamer sits. Top: the program that builds a pipeline. Middle: the pipeline, a chain of elements (plugins). '
             'Bottom: libraries, kernel drivers and hardware that an element calls. Each box has a tag and its own brightness.'),
        FIGURE_GST,
        P('<b>Is the decoder part of GStreamer?</b> Only as a plugin. The core (<code>libgstreamer</code>, a Debian package) does not know <code>mppvideodec</code>: '
          'Rockchip\'s package <code>gstreamer1.0-rockchip1</code> adds the shared library <code>libgstrockchipmpp.so</code> to the plugin folder, and the core loads it when a pipeline needs it (box in the figure). '
          'The plugin links '
          '<code>librockchip_mpp</code> and <code>librga</code> directly and shares the frame buffers with them. <b>Does GStreamer use FFmpeg?</b> Not on this board: '
          '<code>qtdemux</code> (the MP4 parser) and <code>h264parse</code> are GStreamer\'s own code, and the <code>gst-libav</code> plugin, which would wrap FFmpeg, is not installed. '
          'FFmpeg is a separate route (OpenCV\'s <code>CAP_FFMPEG</code>, L02 Step 2) that ends in the same MPP. '
          'OpenCV with <code>CAP_GSTREAMER</code> is only an application on top: it links libgstreamer and reads frames from <code>appsink</code>.'),
        KEYWORDS(['<b>element</b> (元素): one processing block of a GStreamer pipeline, for example <code>v4l2src</code>, <code>qtdemux</code> or <code>mppvideodec</code>. '
                  'Each one is a plugin (插件), a shared library loaded when needed.',
                  '<b>pad</b> (接口) and <b>caps</b> (媒体类型): a pad is an input or output of an element; caps are the media type on it, such as <code>video/x-raw, format=NV12</code>. '
                  'Two linked pads must agree on the caps.',
                  '<b>appsink</b>: the last element; it hands each frame to your program (OpenCV reads from it).',
                  '<b>ISP</b> (image signal processor): turns the sensor\'s RAW Bayer data into a colour image (demosaic, noise, colour). Its output stage (the resizer) can then scale it.',
                  '<b>3A</b>: auto exposure, auto white balance, auto focus. On this board <code>rkaiq_3A.service</code> runs them in user space.',
                  '<b>MPLANE vs single-planar</b>: two V4L2 buffer APIs. The rkisp driver offers only MPLANE on kernel #31; our patch (#32) adds single-planar, which OpenCV 4.2 needs.',
                  '<b>UVC</b>: the USB video class; any UVC webcam works with the generic <code>uvcvideo</code> driver.',
                  '<b>REQBUFS</b>: the V4L2 call that sets how many frame buffers the driver and the program share.'])),
    steps=(
        STEP(1, 'List the cameras and test every backend',
             CMD('board', '''cd ~/claude-lab/app
python3 py/camera_check.py'''),
             REF('L03_camera_check.txt', 'camera_check.py'),
             P('On kernel <code>#31</code> the <code>cv</code> row fails to open (no single-planar capture); the other rows stay the same. '
               'The OpenCV warning <code>Unable to get camera FPS</code> is harmless: rkisp does not implement frame-interval queries.')),
        STEP(2, 'Find the reason for 20 fps: count the buffers',
             CMD('board', '''strace -f -e trace=ioctl -o /tmp/gst.strace timeout 10 gst-launch-1.0 -q v4l2src device=/dev/video0 num-buffers=10 ! \\
    video/x-raw,format=NV12,width=1280,height=960 ! fakesink
grep -E 'REQBUFS.*count=[1-9]' /tmp/gst.strace
strace -f -e trace=ioctl -o /tmp/ctl.strace v4l2-ctl -d /dev/video0 --set-fmt-video=width=1280,height=960,pixelformat=NV12 \\
    --stream-mmap=4 --stream-count=10 --stream-to=/dev/null
grep -E 'REQBUFS.*count=[1-9]' /tmp/ctl.strace'''),
             OUT(ref('L03_camera_check.txt', 'gst-launch') + '\n' + ref('L03_camera_check.txt', 'v4l2-ctl -d', grep='REQBUFS')),
             P('With only 2 buffers, one is being filled by the ISP and one is with the application; when the application is a little late, the ISP has no free '
               'buffer and drops a frame. GStreamer 1.16\'s <code>v4l2src</code> has no property to raise the count, so the course reads the OV8858 '
               'through <code>v4l2-ctl --stream-mmap=4 --stream-to=-</code> and converts NV12 in Python/C++.')),
        STEP(3, 'Take a picture with the chosen backend and look at it',
             CMD('board', '''python3 py/camera_check.py --dev /dev/video0 --backend v4l2ctl --size 1280x960 --frames 90 --snap results/l03/ov8858.jpg
python3 py/camera_check.py --dev /dev/video0 --backend v4l2ctl --size 640x480 --frames 1 --snap results/l03/first.jpg'''),
             P('Copy both to Windows. The second one is taken right after the stream starts: it is darker and tinted, because rkaiq only starts adjusting '
               'exposure and white balance when streaming begins (you saw the same in the single-planar FFmpeg test). After ~1–2 s the image is stable. '
               'Detection on the first frames is therefore less reliable.')),
        STEP(4, 'Optional: the USB camera\'s formats',
             CMD('board', '''v4l2-ctl -d /dev/video9 --list-formats-ext | grep -E "\\[|Size" | head -12'''),
             P('UVC cameras offer YUYV (uncompressed, bandwidth-limited at high resolutions) and MJPG (compressed). For 640×480 YUYV at 30 fps is fine.'))),
    tips=['Only one program can stream from a camera at a time. <code>Device or resource busy</code> means another reader is still running: <code>fuser -v /dev/video0</code>.',
          'Keep <code>rkaiq_3A.service</code> active (<code>systemctl is-active rkaiq_3A.service</code>). Without it the OV8858 image stays dark/green.',
          'The rkisp node numbers can change between boots or kernels; <code>py/camera_check.py</code> finds the main path by name (<code>rkisp_mainpath</code>).',
          'The v4l2-ctl pipe sends 1.8 MB per 1280×960 frame through a pipe (55 MB/s at 30 fps). That is fine on this board; for 1632×1224 it is 3 MB per frame.',
          'In a dim room the sensor may lengthen exposure and the frame rate can drop below 30 for every backend.'],
    questions=[
        ('Why can OpenCV 4.2\'s CAP_V4L2 open the OV8858 on kernel #32 but not on #31?',
         P('OpenCV 4.2\'s V4L2 backend only uses <code>V4L2_BUF_TYPE_VIDEO_CAPTURE</code> (single-planar). The rkisp main path on #31 offers only '
           '<code>VIDEO_CAPTURE_MPLANE</code>; our #32 patch adds a single-planar interface to the same queue.')),
        ('GStreamer and v4l2-ctl both use the multiplanar API. Why the different frame rate?',
         P('Buffer count: <code>REQBUFS count=2</code> vs <code>count=4</code>. Two buffers are not enough to keep the ISP fed while the application holds one.')),
        ('You ask for 1280×960. Do you get a crop or the full view?',
         BOX('tip', 'ISP (image signal processor)',
             P('Turns the sensor\'s RAW Bayer data into a colour image (demosaic, noise, colour). The core modules do not resize: the <b>output stage after them '
               '(dual-crop, then the resizer RSZ)</b> does. See the zoom "Inside rkisp" in the Background figure.')) +
         P('The full view, scaled by the resizer in the ISP\'s output stage (main path). The sensor still runs its 1632×1224 mode.')),
        ('Why is the first frame dark?',
         P('3A (auto exposure / white balance) only starts converging after STREAMON; the first frames use default sensor settings.'))],
    interview=[
        ('Explain single-planar vs multi-planar V4L2 and why an application might fail to open a camera.',
         P('Multi-planar buffers can keep each plane (e.g. Y and UV) in separate memory and use <code>v4l2_pix_format_mplane</code>; the capability bit is '
           '<code>V4L2_CAP_VIDEO_CAPTURE_MPLANE</code>. Apps that only know single-planar check <code>V4L2_CAP_VIDEO_CAPTURE</code> and refuse the device. '
           'Fix in the app (support MPLANE), with a wrapper (GStreamer, libv4l, a pipe), or in the driver (expose both).')),
        ('How many capture buffers do you queue and why?',
         P('At least 3–4 for a live ISP: one being written, one being read by the app, one or two spare so a late consumer does not starve the hardware. '
           'Too many add memory and latency.'))],
    files=['<code>app/py/camera_check.py</code> · <code>app/py/sources.py</code> (<code>open_camera</code>) · <code>app/cpp/src/sources.hpp</code> (<code>PipeSource</code>)'],
    done=['camera_check.py shows ~30 fps for v4l2ctl and the USB camera on your kernel',
          'You found <code>count=2</code> vs <code>count=4</code> in the strace yourself',
          'You saw the 3A warm-up in a first-frame snapshot'],
)
