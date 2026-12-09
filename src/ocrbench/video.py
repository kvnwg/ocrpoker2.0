"""Video path for controlled-fixture recordings (RESEARCH_LOG E016). A side path, not a pipeline change.

A video of `ocrbench display --ids ... --seconds N` shows each card for N seconds. This module
  1. scans every frame with marker detection and id decoding only (no OCR),
  2. groups consecutive frames that show the same card into windows (short blips, such as an
     unidentified frame during a card change, are dropped and do not split a window),
  3. keeps k evenly spaced frames from the steady middle of each window (the central `middle`
     share), so frames near a card change are never used,
  4. writes those frames as lossless PNG outside git and returns them as ordinary Samples with
     condition "video", which the unchanged v1 pipeline evaluates like photos.
The id seen by the scan is only used to pick frames; the pipeline localizes and identifies each
kept frame again, exactly as for photos.
"""
from __future__ import annotations

import json
from pathlib import Path

import cv2

from . import calibration as C
from . import fixtures as F
from .capture import parse_setup
from .dataset import sha256
from .samples import Sample


def probe(path) -> dict:
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise RuntimeError(f"cannot open video {path}")
    out = {"width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
           "fps": float(cap.get(cv2.CAP_PROP_FPS)), "frames": int(cap.get(cv2.CAP_PROP_FRAME_COUNT))}
    cap.release()
    out["seconds"] = out["frames"] / out["fps"] if out["fps"] else float("nan")
    return out


def _identify(img) -> dict:
    cal = C.calibrate(img)
    if not cal.ok:
        return {"markers": cal.n_markers, "family": cal.family, "fid": None}
    fid = F.decode_id_from_canonical(cv2.cvtColor(C.warp_to_canonical(img, cal.H), cv2.COLOR_BGR2GRAY))
    return {"markers": cal.n_markers, "family": cal.family, "fid": fid,
            "px_per_card_px": cal.metrics.get("px_per_canvas_px")}


def scan(path, every: int = 1) -> list:
    """One row per scanned frame: index, time, markers found, family, decoded id."""
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    rows, i = [], 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        if i % every == 0:
            rows.append({"i": i, "t": i / fps, **_identify(img)})
        i += 1
    cap.release()
    return rows


def windows(rows: list, min_frames: int = 15) -> list:
    """Windows of frames showing one card. Runs of one id shorter than `min_frames` (card change
    blips, unidentified frames) are dropped, then neighbouring runs of the same card are merged."""
    runs: list = []
    for r in rows:
        key = (r["family"], r["fid"]) if r.get("fid") is not None else None
        if runs and runs[-1]["card"] == key:
            runs[-1]["frames"].append(r["i"])
        else:
            runs.append({"card": key, "frames": [r["i"]]})
    merged: list = []
    for w in runs:
        if w["card"] is None or len(w["frames"]) < min_frames:
            continue
        if merged and merged[-1]["card"] == w["card"]:
            merged[-1]["frames"] += w["frames"]
        else:
            merged.append(w)
    return [{"family": w["card"][0], "fid": w["card"][1], "first": w["frames"][0], "last": w["frames"][-1],
             "n_identified": len(w["frames"]), "frames": w["frames"]} for w in merged]


def pick(window: dict, k: int = 5, middle: float = 0.5) -> list:
    """k frame indices evenly spaced inside the central `middle` share of the window's frames."""
    fr = window["frames"]
    n = len(fr)
    lo = int(round(n * (1 - middle) / 2))
    hi = max(lo + 1, int(round(n * (1 + middle) / 2)))
    core = fr[lo:hi]
    if len(core) <= k:
        return list(core)
    step = (len(core) - 1) / (k - 1) if k > 1 else 0
    return [core[int(round(j * step))] for j in range(k)] if k > 1 else [core[len(core) // 2]]


def color_info(path) -> dict:
    """Pixel format and colour tags of the first video stream (needs ffprobe; {} without it)."""
    import shutil
    import subprocess
    if not shutil.which("ffprobe"):
        return {}
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=pix_fmt,color_space,color_transfer,color_primaries,color_range,bit_rate,codec_name",
                        "-of", "json", str(path)], capture_output=True, text=True)
    try:
        return json.loads(r.stdout)["streams"][0]
    except Exception:  # noqa: BLE001
        return {}


def is_hlg(info: dict) -> bool:
    return info.get("color_transfer") == "arib-std-b67"


# HLG (ITU-R BT.2100) constants and the BT.2020 -> BT.709 linear-light primaries matrix (BT.2087).
_HLG_A, _HLG_B, _HLG_C = 0.17883277, 0.28466892, 0.55991073
_M2020_TO_709 = None


def hlg_to_sdr(rgb16):
    """HLG BT.2020 R'G'B' (uint16 full range, RGB order) -> 8-bit SDR BT.709 BGR.

    Inverse HLG OETF to scene light, BT.2100 OOTF with system gamma 1.2 (nominal 1000 cd/m2 display), BT.2020
    to BT.709 primaries, display peak mapped to SDR white (no highlight clipping), sRGB encode. A fixed,
    standard conversion with no free parameter; no per-frame tuning. (Mapping HLG reference white, 75%
    signal, to SDR white instead clipped the whole screen in E016, because a lit screen sits near 90% signal.)"""
    import numpy as np
    global _M2020_TO_709
    if _M2020_TO_709 is None:
        _M2020_TO_709 = np.array([[1.6605, -0.5876, -0.0728], [-0.1246, 1.1329, -0.0083],
                                  [-0.0182, -0.1006, 1.1187]], np.float32)
    e = rgb16.astype(np.float32) / 65535.0
    lin = np.where(e <= 0.5, e * e / 3.0, (np.exp((e - _HLG_C) / _HLG_A) + _HLG_B) / 12.0)
    ys = lin @ np.array([0.2627, 0.6780, 0.0593], np.float32)
    disp = lin * np.power(np.maximum(ys, 1e-6), 0.2)[..., None]      # OOTF, gamma 1.2, relative to 1000 cd/m2
    sdr = np.clip(disp @ _M2020_TO_709.T, 0.0, 1.0)
    enc = np.where(sdr <= 0.0031308, 12.92 * sdr, 1.055 * np.power(sdr, 1 / 2.4) - 0.055)
    out = np.clip(enc * 255.0 + 0.5, 0, 255).astype(np.uint8)
    return out[..., ::-1].copy()


def _extract_ffmpeg_hlg(path, want: set, out_dir: Path) -> dict:
    """Decode with ffmpeg at 16 bits per channel (BT.2020 matrix, limited to full range), convert HLG to SDR."""
    import subprocess

    import numpy as np
    info = probe(path)
    w, h = info["width"], info["height"]
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:v:0", "-vf",
           "scale=in_color_matrix=bt2020:in_range=tv:out_range=pc,format=rgb48le",
           "-fps_mode", "passthrough", "-f", "rawvideo", "-"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)  # stopped early on purpose
    size = w * h * 3 * 2
    saved, i = {}, 0
    try:
        while want - set(saved):
            buf = proc.stdout.read(size)
            if len(buf) < size:
                break
            if i in want:
                p = out_dir / f"f{i:05d}.png"
                if not p.exists():
                    rgb = np.frombuffer(buf, np.uint16).reshape(h, w, 3)
                    cv2.imwrite(str(p), hlg_to_sdr(rgb))
                saved[i] = p
            i += 1
    finally:
        proc.stdout.close()
        proc.kill()
        proc.wait()
    return saved


def extract(path, indices, out_dir, decode: str = "opencv") -> dict:
    """Decode the video once and save the listed frames as lossless PNG. Returns {index: path}.
    decode: 'opencv' (8-bit, no HDR handling) or 'hlg-sdr' (ffmpeg 16-bit decode + hlg_to_sdr)."""
    want = set(indices)
    if decode == "hlg-sdr":
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        return _extract_ffmpeg_hlg(path, want, out_dir)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(path))
    saved, i = {}, 0
    while want - set(saved):
        ok, img = cap.read()
        if not ok:
            break
        if i in want:
            p = out_dir / f"f{i:05d}.png"
            if not p.exists():
                cv2.imwrite(str(p), img)
            saved[i] = p
        i += 1
    cap.release()
    return saved


DEFAULT_DECODE = "opencv"   # hlg-sdr is a named variant until held-out data shows it helps (CLAUDE.md)


def resolve_decode(video, decode: str = "default") -> str:
    return DEFAULT_DECODE if decode in ("default", "auto") else decode


def video_samples(video, frames_root, session_id: str, setup_folder: str = "", k: int = 5, middle: float = 0.5,
                  split: str = "train", scan_rows: list | None = None, decode: str = "default") -> tuple[list, dict]:
    """Pick, extract and wrap video frames as Samples. Returns (samples, selection record)."""
    from .capture import load_image
    video = Path(video)
    info = probe(video)
    rows = scan_rows if scan_rows is not None else scan(video)
    wins = windows(rows)
    chosen = {w_i: pick(w, k, middle) for w_i, w in enumerate(wins)}
    decode = resolve_decode(video, decode)
    fdir = Path(frames_root) / video.stem / decode
    paths = extract(video, [i for v in chosen.values() for i in v], fdir, decode)
    fps = info["fps"] or 30.0
    setup = {**parse_setup(setup_folder), "capture": "video", "decode": decode}
    vsha = sha256(video)
    samples = []
    for w_i, w in enumerate(wins):
        for i in chosen[w_i]:
            if i not in paths:
                continue

            def load(p=paths[i]):
                return load_image(p), None

            samples.append(Sample(
                frame_id=f"video/{video.name}/f{i:05d}", source="physical-controlled-fixture", split=split,
                loader=load, condition="video", axis="physical", setup=setup, session_id=session_id,
                meta={"video": video.name, "video_sha256": vsha, "decode": decode, "frame_index": i, "t": i / fps,
                      "window": {"family": w["family"], "fid": w["fid"], "first": w["first"], "last": w["last"]}}))
    record = {"video": video.name, "video_sha256": vsha, "probe": info, "color": color_info(video),
              "decode": decode, "setup_folder": setup_folder,
              "k_per_card": k, "middle": middle, "frames_scanned": len(rows),
              "markers_hist": _hist(r["markers"] for r in rows),
              "windows": [{k_: v for k_, v in w.items() if k_ != "frames"} | {"picked": chosen[j]}
                          for j, w in enumerate(wins)]}
    (fdir / "selection.json").write_text(json.dumps(record, indent=1))
    return samples, record


def _hist(xs) -> dict:
    out: dict = {}
    for x in xs:
        out[str(x)] = out.get(str(x), 0) + 1
    return dict(sorted(out.items()))


def video_eval(session: str, root, results, videos=None, setup_folder: str | None = None, engines: str = "auto",
               k: int = 5, middle: float = 0.5, force: bool = False, decode: str = "default",
               route: tuple = ()) -> int:
    """Evaluate the session's videos with every available engine (modes pipeline and reference), one run per
    engine in results/runs/<session>_video_<engine>/ (default decode) or <session>_video-<decode>_<engine>/. If the photo run of the same engine exists
    (results/runs/<session>_<engine>/, from pilot-eval), also write the paired comparison against the
    photos of the same setup to results/<SESSION>_VIDEO_VS_PHOTO.md."""
    import shutil

    from .metrics import paired_runs
    from .pilot import PILOT0, select_engines
    from .pipeline import PipelineConfig, run
    from .report import render_paired, render_v1
    from .store import load_run

    root, results = Path(root), Path(results)
    sdir = root / session
    setup_folder = setup_folder if setup_folder is not None else PILOT0[0]["folder"]
    vids = [Path(v) for v in videos] if videos else sorted(
        p for p in (sdir / "photos" / "videos").glob("*") if p.suffix.lower() in (".mov", ".mp4", ".m4v"))
    if not vids:
        print(f"No video found in {sdir / 'photos' / 'videos'}.")
        return 2
    names = select_engines(engines)
    if names is None:
        return 2
    tag = "video" if resolve_decode(None, decode) == DEFAULT_DECODE else f"video-{decode}"
    rtag = "".join(f"_{k_}-{e}" for k_, e in route)      # e.g. _rank-rank-template
    outs = {n: results / "runs" / f"{session.lower()}_{tag}_{n.replace('+', '-')}{rtag}" for n in names}
    exist = [str(o) for o in outs.values() if o.exists()]
    if exist and not force:
        print("Run directories already exist (use --force to overwrite):\n  " + "\n  ".join(exist))
        return 1
    samples = []
    for v in vids:
        print(f"Scanning {v.name} (marker detection only) ...")
        s, rec = video_samples(v, sdir / "video_frames", session, setup_folder, k, middle, decode=decode)
        p = rec["probe"]
        col = rec["color"]
        print(f"  {col.get('codec_name')} {col.get('pix_fmt')}, transfer {col.get('color_transfer')}; decode {rec['decode']}")
        if is_hlg(col):
            print("  note: this is iPhone HDR video (HLG). For the rig, turn HDR Video off "
                  "(Settings > Camera > Record Video > HDR Video).")
        print(f"  {p['width']}x{p['height']}, {p['fps']:.2f} fps, {p['seconds']:.1f} s; {len(rec['windows'])} cards "
              f"found, {len(s)} frames kept ({k} per card from the middle {middle:.0%} of each window)")
        for w in rec["windows"]:
            print(f"    {w['family']} {w['fid']}: frames {w['first']}-{w['last']} ({w['n_identified']} identified), "
                  f"kept {w['picked']}")
        samples += s
    lines = []
    for n in names:
        shutil.rmtree(outs[n], ignore_errors=True)
        print(f"Running {n} ...")
        r = run(samples, PipelineConfig(engine=n, route=tuple(route), modes=("pipeline", "reference")), outs[n])
        (outs[n] / "REPORT.md").write_text(render_v1(r) + "\n")
        photo = results / "runs" / f"{session.lower()}_{n.replace('+', '-')}"
        if photo.exists() and not route:
            res = paired_runs(r, load_run(photo), "video", setup_folder)
            lines.append(f"<!-- engine: {n} -->\n" + render_paired(res, f"video ({n})", f"photo ({n})"))
        else:
            print(f"  no photo run {photo} yet; run `ocrbench pilot-eval` first for the paired comparison")
    if lines:
        cmp = results / f"{session.upper()}_{tag.upper()}_VS_PHOTO.md"
        cmp.write_text("\n\n".join(lines) + "\n")
        print(f"Paired comparison: {cmp}")
    for n in names:
        print(f"  {outs[n]}/REPORT.md")
    return 0
