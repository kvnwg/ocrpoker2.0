import cv2
import numpy as np

from ocrbench import align as A

SW, SH, SFPS = 640, 360, 20.0
CW, CH, CFPS = 800, 600, 25.0
TRUE_A, TRUE_B = 1.0005, 1.3          # t_camera = a * t_screen + b
H_TRUE = np.array([[0.95, 0.04, 70.0], [-0.03, 1.02, 90.0], [1e-5, 2e-5, 1.0]])   # screen -> camera


def _screen_frame(t, seq_start, seq_end, content_len):
    def seq_frame(tt):
        for img, secs in A.sync_sequence(SW, SH):
            if tt < secs:
                return img
            tt -= secs
        return None
    seq_len = sum(s for _, s in A.sync_sequence(SW, SH))
    if t < seq_len:
        return seq_frame(t)
    if t < seq_len + content_len:
        img = np.full((SH, SW, 3), 120, np.uint8)
        x = int(40 + 30 * t) % (SW - 100)
        cv2.rectangle(img, (x, 100), (x + 90, 160), (160, 140, 100), -1)
        return img
    return seq_frame(t - seq_len - content_len)


def _write(path, fps, n, frame_fn, size):
    vw = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), fps, size)
    for i in range(n):
        vw.write(frame_fn(i / fps))
    vw.release()


def test_align_recovers_time_and_homography(tmp_path):
    seq_len = sum(s for _, s in A.sync_sequence(SW, SH))
    content = 14.0
    total = 2 * seq_len + content
    rng = np.random.default_rng(0)
    scr = lambda t: _screen_frame(min(t, total - 1e-3), seq_len, seq_len, content)  # noqa: E731

    def cam(tc):
        ts = (tc - TRUE_B) / TRUE_A
        src = scr(ts) if 0 <= ts < total else np.zeros((SH, SW, 3), np.uint8)
        out = cv2.warpPerspective(src, H_TRUE, (CW, CH), borderValue=(40, 40, 40))
        out = cv2.GaussianBlur(out, (0, 0), 0.8)
        return np.clip(out + rng.normal(0, 3, out.shape), 0, 255).astype(np.uint8)

    _write(tmp_path / "screen.avi", SFPS, int(total * SFPS), scr, (SW, SH))
    _write(tmp_path / "camera.avi", CFPS, int((total + TRUE_B + 0.5) * CFPS), cam, (CW, CH))

    al = A.align(tmp_path / "camera.avi", tmp_path / "screen.avi")
    assert abs(al.time["b"] - TRUE_B) < 0.06 and abs(al.time["a"] - TRUE_A) < 0.003
    H_cam2scr = np.linalg.inv(H_TRUE)
    pts = np.array([[[100.0, 100.0], [500.0, 300.0], [320.0, 180.0]]])
    est = cv2.perspectiveTransform(cv2.perspectiveTransform(pts, H_TRUE), al.H())
    assert np.abs(est - pts).max() < 2.0
    assert al.drift_px is not None and al.drift_px < 2.0
    assert al.notes == []


def test_flash_edges_ignore_mid_grey_content():
    ts = np.arange(0, 20, 0.05)
    vals = np.full(ts.shape, 120.0)
    vals[(ts > 2) & (ts < 2.4)] = 5
    vals[(ts >= 2.4) & (ts < 2.8)] = 250
    vals[(ts >= 2.8) & (ts < 3.2)] = 5
    vals[(ts >= 3.2) & (ts < 3.6)] = 250
    vals[(ts >= 3.6) & (ts < 4.0)] = 5
    vals[(ts >= 4.0) & (ts < 4.4)] = 250
    vals[(ts >= 4.4) & (ts < 4.8)] = 5
    vals[(ts > 10) & (ts < 10.5)] = 150     # ordinary content change: no edge
    bursts = A.flash_edges(ts, vals)
    assert len(bursts) == 1 and [d for _, d in A._flash_part(bursts[0])] == [1, -1, 1, -1, 1, -1]
