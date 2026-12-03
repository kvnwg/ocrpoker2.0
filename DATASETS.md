# DATASETS.md

## Datasets
| Dataset | Source label | Status |
|---|---|---|
| Generated fixtures, family `table` (ArUco 0-3) and `ladder` (ArUco 4-7); ids 0-999 dev, 1000-1999 heldout | simulated when degraded in software | implemented |
| Earlier physical runs (PokerScribe) | secondhand | **not available** (access declined); results quoted only as secondhand priors |
| Pilot-0 (Track A, one session, split `train`) | physical-controlled-fixture | **protocol ready, not shot** |
| Physical fixture sessions (Track A) | physical-controlled-fixture | **none collected yet** |
| Testing Hub sessions (Track B) | physical-testing-hub | **none collected yet**; authorization on file is RA-2026-001 / SUP-2026-847291-TRX, through 2027-06-03 |

## Provenance requirements
Every Testing Hub session must carry: authorization reference, support ticket, scope, environment `Testing Hub`, recorded_by, recording_date, `public_games: false`, `contains_other_users_private_info: false`. `ocrbench validate-dataset` rejects sessions without them. Keep the executed authorization and the support email in `datasets/provenance/`.

## Fixture families
- `table`: six seats (name, stack), pot, five board cards (rank scored; suit rendered but not scored), test patches.
- `ladder`: ten rows of amounts and names at DejaVu em sizes 8, 10, 12, 14, 17, 20, 24, 29, 35, 42 canonical px, same test patches. Measures the smallest readable text; reports digit height in camera pixels (em x 0.729 x camera px per canonical px).
- Both share the canvas (1600x900), id strip and patch positions; the marker ids tell them apart, so a photo identifies its own family. Table rendering is byte-identical to v0 (pinned test).

## Storage
Raw photos and videos are not committed (`.gitignore`): size, and Testing Hub material is confidential under RA-2026-001. They live on Kevin's machine with backups; each session's `index.jsonl` (sha256 per file) makes any copy verifiable. Session metadata, splits and results are committed.

## Layout
```
datasets/
  splits.json                       {"train":[...],"val":[...],"heldout":[...]} session ids, permanent
  provenance/                       executed authorization, support email
  physical/<session_id>/
    session.json
    index.jsonl                     sha256, bytes, setup tags, EXIF per file
    images/<setup-folder>/*.HEIC    e.g. dist-40_yaw-15_light-dim_bright-100_lock-on_scale-1.0
    videos/*.MOV
    annotations/<image_stem>.json   Testing Hub frames only
    fixtures/                       Track A: fixtures_manifest.json (ground truth), display_log.jsonl
```

## Splits and leakage
- Split per recording session, assigned once, never moved. Heldout sessions recorded on separate days with the rig re-set.
- Track A heldout uses fixture ids 1000+ whose text comes from a disjoint word pool.
- Validator fails on identical files (sha256) appearing in different splits.

## Annotation schema (Testing Hub)
```json
{"image": "IMG_0001.HEIC", "annotator": "kevin", "reviewed_by": "",
 "fields": [{"name": "seat2_stack", "kind": "amount", "group": "seat2",
             "polygon": [[x,y],[x,y],[x,y],[x,y]], "legible": true, "text": "12,450"}]}
```
Polygon is TL, TR, BR, BL in source-image pixels. `legible: false` fields are not scored but are used to measure whether engines confidently read unreadable text. If the Hub provides hand-history export, ground truth text is generated from it instead of typed.

## Ground truth validation
Track A: decoded fixture id is parity-checked and cross-checked against the known id in simulated runs. Track B: second-person review of a 10% sample per session, disagreement rate reported.
