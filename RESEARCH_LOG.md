# RESEARCH_LOG.md (experiment ledger)

Each entry: hypothesis, configuration, result, decision. Source labels: `simulated`, `physical-controlled-fixture`, `physical-testing-hub`, `secondhand` (reported elsewhere, not reproduced here).

## P1-P3: transferred prior findings (secondhand, 2026-12-03)
Source: findings summary supplied by Kevin (PokerScribe physical report; OCRpoker BENCHMARKS and RESEARCH_LOG). Not rerun, code not seen.
- P1 (physical, Apple Vision, generic tokens): 63.6-72.1% correct, 12.4-14.8% incorrect, 13.2-24.1% missing across three uncontrolled runs. Small text worst. Confidence barely separated correct (0.95-0.96) from incorrect (0.89-0.90). Unidentified frames excluded from accuracy.
- P2 (synthetic, 8 interface families): clean Tesseract 83.4% vs RapidOCR 67.9%; degraded with ground-truth geometry 21.4% vs 17.6%; with detected geometry 3.7% vs 5.3%. Localization was a large additional loss on top of degradation.
- P3: RapidOCR dropped the pound sign in 58/187 clean fields; missing reads were the most frequent failure in 9/10 degraded runs; no preprocessing proven.
- Decision: v2 must measure localization separately (ADR-001), score confidence calibration per engine, include small text, and treat currency/abbreviated number formats in the shared grammar.

## E001: harness v0 smoke (simulated, 2026-12-03)
- Hypothesis: fiducial calibration plus fixed crops give a working end-to-end harness.
- Config: fixtures 0-5, clean and tilt30, Tesseract and RapidOCR (full pipeline), preproc basic.
- Result: works end to end. Two harness defects found: (a) Tesseract runs as a subprocess, so its CPU and memory were missing from resource numbers; fixed by sampling the process tree and counting child CPU. (b) RapidOCR's full detect+recognize pipeline fragments single-line crops (for example `508,067` read as `508`, `8`, `061`, `>`, `1`) at about 1 s per crop; recognition-only mode reads them correctly at about 15 ms.
- Decision: benchmark RapidOCR in both modes as separate engines (`rapidocr`, `rapidocr-rec`); disable engine-internal score filtering so one shared rejection policy applies.

## E002: simulated dev baselines (simulated, 2026-12-03)
- Hypothesis: engine ranking under controlled artefacts, as a harness check and a golden reference for refactoring. Not a physical or Testing Hub claim.
- Config: dev fixtures 0-11, 22 conditions (clean, tilt, glare, moire, blur, exposure, JPEG, small scale), preproc basic, Linux 2 vCPU. Runs: `results/runs/dev_tesseract_basic`, `results/runs/dev_rapidocrrec_basic`.
- Result (overall, no CIs yet): Tesseract exact 85.3%, record 29.2%, 73 ms per crop; RapidOCR-rec exact 85.6%, record 11.7%, 12 ms per crop. Complementary by kind (amounts 86.1% vs 96.1%; ranks 84.7% vs 75.8%). Calibration failed 0% in every condition. Clean-frame record accuracy only 50% (Tesseract) and 8% (RapidOCR-rec) despite 97%/87% field accuracy. Confidence AUROC 0.94 (Tesseract) vs 0.56 (RapidOCR-rec).
- Decision: keep as goldens. Do not choose an engine from this. Cancelled the remaining simulated preprocessing ablations: preprocessing must be decided on physical held-out data, and simulated sweeps duplicate OCRpoker's richer generator.

## E003: architecture review (2026-12-03)
- Trigger: Kevin asked for a critical review and a better architectural approach.
- Finding: v0 hides localization (fiducials), has separate Track A/B code paths, no error attribution, unfair engine comparison, no uncertainty, run-time metrics, in-process engines, no small-text probe.
- Decision: ADR-001 proposed (paired-sample data model, staged pipeline with oracle injection and digital-reference ceiling, fiducials as ground truth for marker-free localizers, engine workers with per-kind routing, SQLite predictions store with bootstrap CIs, fixture families plus text ladder, guided sessions with EXIF time matching, Testing Hub layout profiles). Status: awaiting go-ahead. Physical collection (A-train-1) on hold until the v2 fixtures exist.

## E004: M0 freeze (2026-12-03)
- v0 committed as the first commit on `main` (d8cd0f9) with golden checksums (`results/runs/GOLDENS.sha256`) and a test that fails if any golden byte changes.
- Tag `v0-freeze` created locally; pushing it returned HTTP 403 from the session's git proxy (branch pushes work). Not retried. Published the same commit as branch `archive/v0-freeze` instead. Kevin can push the tag from his machine if he wants one.

## E005: audit outcome (2026-12-03)
- Read-only access to OCRpoker was declined; earlier physical images (PokerScribe) are not available. Kevin: "we'll have to do our own testing."
- Decision: no reuse, no import. Secondhand findings (P1-P3) stay as priors. Pilot-0 moves to the front of the physical work.

## E006: M1 run format and metrics (2026-12-03)
- Hypothesis: every reported number can be a pure function of stored per-field predictions.
- Decision: JSONL run format v1 (manifest, frames, predictions with raw engine text) instead of the SQLite store proposed in ADR-001; v0 already stored raw predictions, and the scale (thousands of rows per run) does not need a database.
- Result: from the stored v0 files alone, `metrics.py` reproduces both golden `summary.json` files exactly: overall and all 22 conditions, every count, rate, percentile and per-kind value (floating means within 1e-12), and every per-field flag (exact, edit distance, missing, rejected, confident-wrong) on all 9,504 rows.
- New: 95% cluster bootstrap (12 fixture clusters). Tesseract (whitelists) exact match 85.3% [83.9, 86.7]; RapidOCR-rec 85.6% [82.2, 88.7]; complete record 29.2% [17.8, 40.5] vs 11.7% [3.0, 24.4]. Simulated; the overall exact-match difference is not established.

## E007: M2 staged pipeline (2026-12-03)
- Hypothesis: the staged v1 pipeline with the v0 configuration reproduces v0 predictions exactly, and oracle modes attribute losses.
- Changes: Tesseract split into `tesseract` (no hints, the fair baseline) and `tesseract+wl` (v0 whitelists). The legacy runner maps `tesseract` to `tesseract+wl` so v0 behaviour is unchanged.
- Result (subset test, 2 fixtures x 5 hard conditions): 0 differences in decoded text, confidence or stage for both engines (180 fields each). Full-scale result in E009.
- Table fixture rendering and simulated degradations pinned by hash before the family refactor and verified byte-identical after it.

## E008: confidence-calibration comparison on the v0 goldens (simulated, 2026-12-03)
- Setup: 7 methods (raw, 10-bin histogram, Platt, isotonic, Platt per kind, isotonic per kind, logistic on confidence + grammar validity + kind), 4 grouped folds by fixture, out-of-fold predictions, threshold for a 99% accepted-accuracy target chosen on training folds.
- Tesseract (+wl): raw confidence already ranks well (AUROC 0.94). Isotonic per kind lowers Brier by 13.9 x1e-3 [7.8, 20.1] at the same coverage (85.4% vs 85.0% at about 99% accepted accuracy).
- RapidOCR-rec: raw confidence barely ranks (AUROC 0.56); global maps fix the scale (ECE 0.21 to under 0.02) but cannot rescue ranking (coverage at the 99% target about 0%). Per-kind and feature methods recover ranking (AUROC 0.85 to 0.89) and accept 60-66% of reads at about 98.5% accuracy.
- Interpretation: the useful signal for RapidOCR is field kind and grammar validity, not its confidence. Hypothesis for physical data; no method selected.

## E009: full-scale v1 simulated runs (2026-12-03)
- Runs (inference only, `scripts/run_v1_benchmarks.sh`): `v1_sim_dev_tesseract-wl`, `v1_sim_dev_tesseract`, `v1_sim_dev_rapidocr-rec` (12 dev table cards x 22 conditions x 3 modes) and two ladder runs (6 cards x 10 conditions). Reports rebuilt from stored predictions (`scripts/make_reports.sh`).
- M2 acceptance at full scale: pipeline predictions equal the v0 goldens on all 4,752 rows for both `tesseract+wl` and `rapidocr-rec` (0 differences; `scripts/check_v1_equivalence.py`).
- Error budget (simulated): digital-reference ceiling 98.1% (`tesseract`), 97.7% (`tesseract+wl`), 89.4% (`rapidocr-rec`); camera loss 13.5, 13.3 and 3.5 points; localization loss near zero. Tesseract is camera-limited, RapidOCR-rec recognizer-limited (ranks 71.7% even on clean crops).
- Whitelists: on clean crops they lift Tesseract names (94.4% to 98.6%) and drop ranks (100% to 93.3%). Routing per kind is a hypothesis to test on photos.
- Artefact: under simulated moire 0.6 and 1.0 the true-geometry mode scores below ArUco (-6.0 and -10.6 points). The synthetic stripe grid interacts with resampling phase, so true geometry is not an upper bound when aliasing is simulated. Another reason not to lean on synthetic sweeps.
- Ladder: Tesseract also misreads some of the largest bold names on clean digital crops ("Nova155" as "Noval155"), which made "every larger size reliable" return none. Added a reference-relative measure, the smallest size where the camera stops limiting (pipeline within 10 points of the reference at that size and all larger). Simulated: about 7-9 camera px digit height without blur, higher with tilt and blur.
- Decision: no engine choice from simulation. Pilot-0 next. E003's "A-train-1 on hold" is superseded (ADR-001 amendment 8).

## E010: independent verification (2026-12-03)
- Kevin asked for named sub-agents with models chosen to save credits. `docs-checker` (Haiku) found 9 stale or inconsistent doc statements, no banned dashes, and no CLI mismatches; fixed. `results-verifier` (Sonnet) recomputed every mode summary, error-budget point estimate, per-condition exact match and ladder cell from the stored predictions with its own code (no `ocrbench` import): all PASS, 0 mismatches; reference rows consistent across conditions.

## E011: Pilot-0 tooling (2026-12-03)
- Added `scripts/setup_mac.sh` (Tesseract, venv, HEIC, Apple Vision, checks, Pilot-0 folders), `ocrbench doctor` (one test read per engine), `ocrbench pilot-setup` (exact block folders, SHOTLIST.md with per-block display commands, session.json) and `ocrbench pilot-check` (photo counts, card identity per photo, framing problems; no OCR).
- Found while testing a clean install: the dependency pin asked for RapidOCR >= 1.3, which pip cannot resolve, while every result so far used 1.2.3. Pinned `rapidocr-onnxruntime==1.2.3` so the Mac runs the tested engine and API.
- Checked 12 MP (4032x3024) simulated frames: markers are found in about 85 ms when all four corners are in frame; a close-up with a corner out of frame fails calibration, which is what `pilot-check` flags.

## E012: pilot-eval (2026-12-03)
- Added `ocrbench pilot-eval`: ingests a shot session once (split train), runs every available engine (tesseract, tesseract+wl, rapidocr-rec, applevision) in modes pipeline and reference on the Mac, writes results/runs/<session>_<engine>/ with REPORT.md plus results/<SESSION>_COMPARE.md; the top-level rig photo is skipped.
- Review before merge (Opus): ran `pilot-check` and `pilot-eval` end to end on a simulated 32-photo session saved as 12 MP HEIC with a rig photo and real engines (`tesseract+wl`, `rapidocr-rec`): ingest, evaluation, rig-photo skip, reports and the per-distance ladder table all worked (about 35 s here). Found and fixed: `pilot-check` said READY although photos with 2 of 4 corner markers could not be used. Now 1-3 markers found means RETAKE (card cut off or covered) and blocks the verdict; 0 markers or an unreadable id are kept as data.

## E013: Pilot-0 block A, first physical photos (physical-controlled-fixture, 2026-12-03)
- Data: 9 iPhone photos (6 table cards, 3 ladder cards), 40 cm, square on, AE/AF locked, MacBook Air screen. Received through chat upload: JPEG 2576x1932, about 0.6 MB, EXIF removed (the upload path downscaled and recompressed them). Preliminary; not ingested as the final session.
- Calibration: 9/9 photos localized and identified (corner residual about 3 canonical px vs under 1.4 in simulation; camera px per card px about 1.31 in these downscaled files).
- Exact match, full pipeline [95% CI, 9 frames]: tesseract 92.9% [87.2, 97.7], tesseract+wl 92.9% [87.2, 97.6], rapidocr-rec 75.0% [60.9, 86.1]. Digital-reference exact 98.8 / 99.4 / 91.1%.
- Tesseract table misses: 8 of 9 are amount fields on the two light-theme cards (fixtures 1 and 3), read as garbage at confidence about 0, while the clean reference reads them. Those frames have about 2x the moire metric of the dark-theme frames (7.0-7.7 vs 3.2-3.9) and visible LCD stripe moire. Hypothesis: moire on light backgrounds breaks thin regular-weight digits; bold names survive.
- Ladder at 40 cm (tesseract): em 12 and larger 6/6 at every size; em 8 4/6, em 10 5/6.
- RapidOCR-rec errors are recognizer-side: case changes, underscores read as spaces, a spurious leading "W" from the panel edge, card ranks returned as CJK or full-width characters (default Chinese+English model).
- Instrument problem: `glare_fraction` and `mae_vs_reference` are invalid on photos (0.5-0.9 on dark cards) because they compare raw gray levels without correcting for display gamma and exposure. Needs photometric normalisation before use.
- Next: remaining blocks; full-resolution originals to test whether the moire is in the capture or added by the upload downscaling. Candidate fix to test without inference: NFKC normalisation in the grammar (`ocrbench redecode`).

## E014: Pilot-0 blocks B and C, distance and angle (physical-controlled-fixture, 2026-12-03)
- Data: 16 chat-upload photos (same 2576x1932 JPEG path as E013): 70 cm, 110 cm, 30 deg and 45 deg; each block is table cards 0-2 plus one ladder card. All 25 Pilot-0 photos so far localized and identified. One photo per card per condition, so per-condition numbers have no usable intervals; read them as observations, not estimates.
- Tesseract table fields exact (54 per block): 70 cm 53, 110 cm 52, 30 deg 52, 45 deg 50. The 45 deg misses are all on one frame (l/i and 8/6 confusions on bold names and one amount). RapidOCR-rec 41-45 per block, same recognizer-side errors as E013.
- Light-theme amounts: the E013 failure (fixtures 1 and 3, 14/18 at 40 cm square on) does not repeat at 70 cm, 110 cm, 30 deg or 45 deg (fixture 1 at 17-18/18), although the 45 deg light frame has the highest moire metric of the session (9.5). The moire metric does not predict these failures; the E013 hypothesis is weakened. Open question for full-resolution originals: a sampling-phase effect specific to the close square-on geometry, or the upload recompression.
- Ladder (tesseract), smallest em with every size from there up read on both fields, and digit height in upload px (em x 0.729 x camera px per card px): 40 cm em 8-12 (7.6-11.5 px), 70 cm em 12 (7.3 px), 110 cm em 29 (9.7 px; em 24 at 8.0 px half read), 45 deg em 14 (8.1 px). Working threshold about 8-10 px digit height for sharp captures.
- 30 deg ladder outlier: reliable only from em 29 (22 px). Inspecting the full-resolution crop shows the frame is visibly soft (smeared strokes), while the 45 deg ladder frame is sharp; the 30 deg table frames were fine. Cause unknown (focus or a bump), not attributable to angle. The quality metrics did not flag it: `edge_rise_px` was better on the soft frame (2.5) than on the sharp 45 deg frame (4.5), because the edge is measured on the card border, not on the text. Instrument gap: need a text-region sharpness measure. Asked for one optional retake with a fresh focus lock on the small text.
- Angle: at 45 deg (keystone 1.8) the ladder reads from em 14 at 0.79 camera px per card px, close to 70 cm square on (em 12 at 0.83). On sharp frames, angle up to 45 deg costs little beyond the pixels it removes. Single frames; not established.

## E015: Pilot-0 scope cut to the target rig (2026-12-03)
- Kevin: the intended capture is a phone on a tripod facing the monitor from the front, recording video. Decision (routine, inside scope): drop block D (lamp glare) and block E (handheld, no lock); skip the optional 30 deg ladder retake. Blocks C30 and C45 stay as data, since they show tolerance to an off-axis mount. Pilot-0 is now 25 photos plus one video.
- Video changed from 20 s of one card with no lock (autofocus hunting) to one locked 4K30 recording of the nine block A cards cycling every 4 s (`ocrbench display ... --seconds 4`). It matches the intended use and pairs each video frame with a block A photo of the same card at the same setup.
- Setup rules carried into the rig instead of measured: no light source reflected in the screen, and lock focus on the smallest text that matters (E014 showed a soft frame the current quality metrics do not catch).
- `pilot.py`: blocks can carry `skip` with a reason; `pilot-check` prints them as `[skip]` and they do not block READY; `setup_session` no longer creates their folders. Tests updated (60 passed, `-m "not ocr"`).

## E016: Pilot-0 video path and the HDR decode (physical-controlled-fixture, 2026-12-04)
- Data: `IMG_2334.MOV` (iPhone 18 Pro, iOS 27.2.1), downloaded from Kevin's Drive (40,143,819 bytes, sha256 `88f6273d...de07`), kept in `sessions/A-pilot-0/photos/videos/` (not in git). HEVC Main 10, 1920x1080, 30 fps, 34.7 s, 1,040 frames, 8.6 Mbit/s, **HDR (HLG, BT.2020)**. Block A setup (tripod, square on, 40 cm, AE/AF locked) while `ocrbench display --seconds 4` cycled the nine block A cards. Recording started part way through card 0 (1.4 s of it).
- Change (side path, no pipeline rewrite): `ocrbench/video.py` and `ocrbench video-eval`. Marker-only scan of every frame; consecutive frames with one id form a card window (runs under 15 frames, such as change blips, are dropped); 5 evenly spaced frames from the middle 50% of each window are saved as lossless PNG outside git and evaluated by the unchanged v1 pipeline as samples with condition `video`. Selection is recorded in `video_frames/<video>/<decode>/selection.json`. `ocrbench pair-compare` and `metrics.paired_runs` compare two runs paired by fixture with a shared cluster bootstrap; `video-eval` writes the paired comparison against the photo run automatically when that run exists.
- Scan: 1,011 of 1,040 frames localized and identified (817 with 4 markers, 190 with 3); all 9 cards found, 119-120 identified frames per full window. Camera px per card px 0.71 (chat-upload photos: 1.31; full-resolution photos would be about 2.05).
- Decode finding: OpenCV decodes HLG as if it were SDR (no transfer or matrix handling). Variant `hlg-sdr`: ffmpeg 16-bit decode with the BT.2020 matrix, inverse HLG, BT.2100 OOTF (gamma 1.2), BT.2020 to BT.709, display peak to SDR white, sRGB encode; no free parameter. A first attempt that mapped HLG reference white (75% signal) to SDR white clipped the screen (lit screen white sits near 90% signal); replaced before any OCR run.
- Result, table cards, full pipeline, 6 fixtures x 5 frames (paired, `results/A-PILOT-0_DECODE_<engine>.md`): tesseract 98.7% [97.4, 99.6] with `hlg-sdr` vs 88.9% [85.4, 92.8] with OpenCV, difference +9.8 [+6.5, +13.3] points; tesseract+wl +10.6 [+5.4, +15.0]; rapidocr-rec +10.4 [+6.7, +14.3]. Established on this video. Ladder (tesseract, `hlg-sdr`): every size from em 29 (15 camera px digit height) read 30/30; em 20-24 (10-12 px) 67-77%; OpenCV decode reliable at no size.
- Video vs photos: not run here, because the block A photos are not in this container. Indirect comparison only: block A upload photos had tesseract table fields 99/108 (91.7%) and a ladder threshold of about 8-10 px digit height; the video needs about 15 px. The video has 0.54x the pixels per card pixel and HEVC compression; the paired comparison runs on the Mac once the originals are in place.
- Decision: keep `opencv` as the default decode and `hlg-sdr` as a named variant (CLAUDE.md: no default change without held-out evidence). For the rig, turn HDR Video off and record 4K, which removes the decode question and doubles the pixels.

## E017: text-region sharpness metric (2026-12-04)
- Trigger: E014's soft 30 deg ladder frame was not flagged because `edge_rise_px` is measured on a test patch, not on the text.
- Change: `quality.text_sharpness` (median over text regions, ladder em >= 20 only, of step height / 99th-percentile gradient) as `text_edge_width_px` (canonical), `text_edge_width_cam_px` (x camera px per canonical px) and `text_softness_vs_ref` (vs the same measure on the digital fixture). The pipeline passes family and scale to `frame_quality`; quality stays its own module.
- Simulated check (tests added): grows monotonically with blur sigma 0-4 on table and ladder cards; camera-px value changes under 15% between scale 1.0 and 0.6 at the same blur. Sharp frames 1.1-2.1 camera px, sigma 2 about 3.7-4.1.
- Physical (video, `hlg-sdr`): 1.7-2.2 camera px on every frame (tripod, locked focus), stable on light cards where `edge_rise_px` jumps to 9-11 because the patch clips. Not yet checked on the soft E014 frame (photos not in this container); the Mac rerun of pilot-eval records it. No threshold chosen yet; candidate flag about 3 camera px.
- Note: the OpenCV-decode video runs were produced before this change and lack these fields; predictions are unaffected.

## E018: contrast-filter sweep on the video (physical-controlled-fixture, training split, 2026-12-04)
- Trigger: Kevin suggested trying contrast filters. Training-split exploration; no default changes without held-out evidence.
- Config: `scripts/enhance_sweep.py`; filters `none` (raw crop), `basic` (gray, polarity fix, resize to 64 px height; the default), `stretch` (new: basic plus a 1-99 percentile linear stretch), `clahe`, `otsu`; engines tesseract and rapidocr-rec; both decodes; same 45 video frames; mode pipeline. Differences vs `basic` paired by fixture (9 clusters). Tables: `results/A-PILOT-0_SWEEP_VIDEO-HLG-SDR.md`, `..._VIDEO-OPENCV.md`. Ladder intervals rest on 3 clusters and are not usable.
- Result, all fields, difference vs basic in points (hlg-sdr; opencv):
  - tesseract: stretch +0.6 [-0.1, +1.4]; +0.6 [-0.6, +2.4]. clahe -3.1 [-9.0, +0.8]; -1.9 [-6.0, +2.0]. none -5.4 [-7.5, -3.4]; -7.4 [-12.4, -2.4]. otsu -8.2 [-14.1, -2.8]; -8.8 [-13.3, -4.1].
  - rapidocr-rec: none +8.6 [+4.4, +13.4]; +10.0 [+5.6, +14.6]. stretch +1.7 [-1.3, +4.9]; -1.3 [-2.9, +0.7]. clahe -0.6; +0.2 (not established). otsu -9.5 [-18.1, -2.0]; -8.7 [-13.7, -3.8].
- Interpretation: for Tesseract, `basic` is as good as any contrast filter tried; extra contrast (stretch, CLAHE) does not help measurably and binarisation (Otsu) hurts. RapidOCR-rec is better on raw crops than on the `basic` resize, in both decodes: its own input scaling apparently suits it better than ours. Decode matters far more than any contrast filter (E016: about +10 points).
- Decision: no default change. Hypothesis for the held-out session: `rapidocr-rec` with enhance `none` (a per-engine enhance setting). Run the same sweep on the full-resolution photos on the Mac (`python scripts/enhance_sweep.py --session datasets/physical/A-pilot-0 --engines tesseract,rapidocr-rec,applevision`).

## E019: independent check of E016-E018 (2026-12-04)
- `results-verifier` (Sonnet) recomputed from the stored predictions with its own code (no `ocrbench` import): table and ladder exact for all six video runs, the hlg-sdr tesseract ladder curve and smallest reliable size (em 29), and every contrast-sweep cell and difference vs `basic`. All PASS within 0.05 points; 45 frames per run, fixtures table 0-5 and ladder 0-2 in every run, no duplicate rows. It noted that ladder accuracy is not monotonic in size (em 20: 20/30, below em 14 and 17), consistent with 3 ladder cards being too few for a smooth curve.

## E020: Pilot-0 full-resolution photos and Apple Vision, run on the Mac (physical-controlled-fixture, training split, 2026-12-04)
- Data: the 25 HEIC originals in the five block folders, `ocrbench pilot-eval` on Kevin's Mac with all four engines (branch `pilot0/mac-results`, merged). Summary `results/A-PILOT-0_COMPARE.md`. First ever run of the Apple Vision adapter.
- All fields, full pipeline: tesseract 91.2% [83.0, 97.1] (reference 99.4%, AUROC 0.97); tesseract+wl 89.4% [81.8, 94.8]; apple vision 87.1% [82.0, 91.9] (reference 87.3%, AUROC 0.52); rapidocr-rec 77.4% [70.1, 84.0]. Intervals of tesseract, tesseract+wl and Apple Vision overlap: no ranking established.
- Where they fail differs. Apple Vision reads small text best (ladder at 40 cm straight on: every size from em 8 correct, 60/60; tesseract reliable from em 17) but drops single-character card ranks (34 of its 51 wrong table fields are empty ranks) and underscores in names; its confidence carries no information (AUROC 0.52). Tesseract's table errors are few (10), half names and half amounts.
- Light-card question (E014): persists at full resolution for tesseract. 40 cm straight on, light cards 1 and 3 read 16/18 each, dark cards 18/18; all four light-card errors are the thousands comma read as `7` or dropped (`631,292` as `6317292`). Same pattern as the upload copies, so it is not a compression effect. Small (4 of 36 fields) and on 2 cards only: not established as a light-card effect, worth a targeted check in A-train-1.
- Ladder, smallest em from which every size read correctly, one card per cell except 40 cm (3 cards): tesseract 40 cm 17, 70 cm 12, 110 cm 24, 30 deg 29, 45 deg 20; Apple Vision 8, 10, 12, 14, 10.
- Sharpness (E017 metric) on the soft 30 deg ladder photo `IMG_2328`: `text_softness_vs_ref` 1.44 vs 1.25 for the same card straight on (`IMG_2314`), so the metric now flags the frame E014 could not. 45 deg table 2 (14/18 exact, the worst table photo) has the highest softness, 1.83. No threshold chosen; at least 1.4 looks suspect on this one session.
- Video vs photos, paired by card, 40 cm straight-on block, `hlg-sdr` decode (`results/A-PILOT-0_VIDEO-HLG-SDR_VS_PHOTO.md`): table cards not different (tesseract video 98.7% vs photo 96.3%, +2.4 [-2.2, +7.0]); ladder much worse on video (64.3% vs 90.0%, -25.7 [-30.0, -22.0]; reliable from em 29 vs 17), as expected from 0.71 vs about 2 camera px per card px. rapidocr-rec no difference on either. So 1080p video is fine for table-size text and loses small text.
- Apple Vision video run is invalid and excluded: in `a-pilot-0_video-hlg-sdr_applevision` 96% of fields came back empty with stage `ok`, reference mode only 8.9% exact, and empties grow with run order (nonempty for the first few crops, none after about crop 330 of 1,680). The photo run (928 crops) shows no decay. Cause: Vision stopped returning observations in that process and the adapter ignored the `performRequests_error_` result. Fix in `engines.py`: a fresh handler and request per call, check the returned success flag and error, retry once, then raise so the field records stage `error` instead of a silent empty read. Needs a rerun on the Mac (`ocrbench video-eval --decode hlg-sdr --engines applevision --force`). Also silenced the harmless ffmpeg "Broken pipe" message when `video.py` stops the decoder early.
- Decisions: no default change (training data). Hypotheses for held-out: Apple Vision for names and amounts with Tesseract for single-glyph ranks (per-kind routing); rapidocr-rec with enhance `none` (E018). Tripod rule for the bigger monitor stands: HDR Video off, 4K, digit height at least distance / 140.

## E021: plan changed to GGPoker-first (decision, 2026-12-04)
- Kevin's directive: near-perfect Testing Hub OCR through the iPhone camera, fastest and cheapest route, measured on independent authorized Testing Hub footage. Fixtures and benchmarks are tools only.
- Assessment: Pilot-0 already answered the camera questions that matter (HDR off, 4K, text size rule, Tesseract confidence usable, Apple Vision strong on small text but drops single glyphs). The biggest unknown is now GGPoker itself (fonts, card rendering, amount formats, animations), and no fixture session can answer it.
- Cheapest labelling route: screen-record the Testing Hub on the computer while the iPhone films it. A calibration card shown at the start and end of each recording fixes the screen-to-camera mapping for a tripod that does not move, so labels read from the clean recording transfer to camera frames; the hand-history export cross-checks them. Manual work only where the two disagree.
- Plan in ROADMAP "Next". Track A fixture sessions paused. ADR-001 rules unchanged (stored predictions, metrics from metrics.py, intervals, held-out logging); the Testing Hub footage gets its own dev and held-out recordings.
