# Physical iPhone dataset collection protocol (pilot)

Status: protocol v1. Nothing in this file has been executed yet. No physical-camera result exists.

Two tracks, same structure, so results are comparable:

- **Track A: controlled display fixtures.** Generated test cards (`ocrbench`) shown on a monitor you control. Used for continuous physical-camera testing. Needs no authorization beyond your own equipment.
- **Track B: GGPoker Testing Hub.** Authorized photographs and prerecorded footage of the Testing Hub environment only. Primary domain for platform-specific offline evaluation.

Authorization reference for Track B: RA-2026-001, support ticket SUP-2026-847291-TRX, window 2026-12-03 to 2027-06-03, scope camera/HDMI-UVC capture, OCR and decision-engine evaluation inside the Testing Hub only. Public games are excluded. This protocol never asks for anything from public gameplay, and nothing captured here is used for live strategy.

Do not extrapolate Track A results to Track B. They answer different questions.

---

## 0. Before you start (one time, about 20 minutes)

1. Get a copy of the **executed** authorization document (the PDF we reviewed only carries Tyler Keung's signature; the support email says approval came from the Director of Game Security and Fraud). Save it as `datasets/provenance/RA-2026-001_executed.pdf` and the support email as `datasets/provenance/SUP-2026-847291-TRX.eml` (or PDF print).
2. Ask your GGPoker contact (through the support ticket thread) two things, because the answers change how much labelling you must do:
   - Can Testing Hub hands be exported as **hand history or state logs** (names, stacks, pot, board, cards)? If yes, that is ground truth and annotation drops from hours to minutes.
   - Is it permitted to take **screenshots and screen recordings** of the Testing Hub client, and to keep them on a personal machine for offline evaluation? Get the answer in writing.
3. iPhone settings (Settings > Camera): Grid on; Macro Control off; Night Mode off (Preserve Settings > Night Mode on, then switch it off in the Camera app); Live Photo off; Formats: **High Efficiency** (HEIC photos, HEVC video); Record Video: **4K at 30 fps**; Lock Camera/Mirror front off. Flash off. Keep iOS and the camera app version unchanged for the whole pilot and note the iOS version.
4. Equipment: tripod or phone clamp, tape measure, painter's tape for floor/desk marks, a protractor or printed angle sheet, one desk lamp (for the controlled glare condition). Phone must stay on the tripod for every locked-condition shot; use the volume button or a timer to avoid shaking it.
5. Install on the Mac: `pip install -e .` in the repo, plus `pip install pillow-heif` (needed to read HEIC).

## 1. Three sessions, recorded on separate days

Split is assigned per **recording session**, never per image, and is permanent once assigned.

| Session | Split | Day | Track A fixture ids | Purpose |
|---|---|---|---|---|
| `A-train-1` | train | day 1 | 0-11 | develop preprocessing, choose engine |
| `A-val-2` | val | day 2 (re-set the rig from scratch) | 12-23 | tune thresholds, compare candidates |
| `A-heldout-3` | heldout | day 3 or later (different time of day) | 1000-1011 | final test, looked at rarely, never tuned on |

Track B uses the same three-session split with ids `B-train-1`, `B-val-2`, `B-heldout-3`, each recorded on a different day from the others. Keep Track B hands from different sessions different from one another (do not replay the same hands in two sessions).

Re-setting the rig between sessions matters: re-measure distances, re-aim the phone, and let ambient light be whatever it naturally is at that time. Variation between sessions is the point; it measures generalization.

## 2. Track A: controlled display fixtures (per session, about 45 minutes)

### Display setup
- Use one monitor you can fully control. Disable True Tone, Night Shift, auto-brightness and any HDR mode. Note monitor model, native resolution, and refresh rate.
- Run `ocrbench display --ids <session ids> --seconds 6 --screen <W>x<H> --log sessions/<session>/display_log.jsonl`. Default scale 1.0 is pixel-exact and centred; keep it unless the block says otherwise.
- Each fixture self-identifies (id strip, four corner markers). Take **one photo per fixture** as it appears. Missing a fixture is fine; do not retake for sharpness. Blurry frames are data.
- Also run `ocrbench export-fixtures --ids <ids> --out sessions/<session>/fixtures` once, so the exact ground-truth manifest is kept with the session.

### Shot list (photos, native Camera app, 1x main lens, portrait or landscape, whichever frames the whole fixture with all four corner markers visible)

Folder names encode the setup: `dist-<cm>_yaw-<deg>_light-<room|dim|dark|glare>_bright-<pct>_lock-<on|off>_scale-<1.0|0.9>`. `lock-on` means tap-and-hold on the screen center until "AE/AF LOCK" appears, then shoot.

| Block | Folder name | Setup | Fixtures | Photos |
|---|---|---|---|---|
| 1 baseline | `dist-40_yaw-0_light-room_bright-100_lock-on_scale-1.0` | phone square to screen, 40 cm, room lights on | all 12 | 12 |
| 2 distance | `dist-70_yaw-0_...` and `dist-110_yaw-0_...` (rest as block 1) | 70 cm, 110 cm | first 6 | 12 |
| 3 viewing angle | `dist-40_yaw-15_...`, `yaw-30`, `yaw-45` (rest as block 1) | rotate monitor or move phone to the marked angle, measure with protractor | first 6 | 18 |
| 4 lighting | `light-dim`, `light-dark` (rest as block 1) | room lamps dimmed, then only the monitor lit | first 6 | 12 |
| 5 glare | `light-glare` (rest as block 1) | desk lamp placed so a clear reflection lies across part of the screen; note lamp position in session.json | first 6 | 6 |
| 6 brightness | `bright-50` (rest as block 1) | monitor brightness 50% | first 6 | 6 |
| 7 unlocked AF/AE | `lock-off` (rest as block 1) | no AE/AF lock; tap to focus once like a normal user | first 6 | 6 |
| 8 non-native scale (moire probe) | `scale-0.9` (rest as block 1) | `ocrbench display --scale 0.9` | first 3 | 3 |
| | | | **Photos per session** | **75** |

### Videos per session (Track A, 4 files, `videos/`)
| File name | Content |
|---|---|
| `V1-static-locked-4k30.mov` | one fixture held on screen, 40 cm, AE/AF locked, 30 s (baseline stability) |
| `V2-static-unlocked-4k30.mov` | same, AE/AF not locked, 30 s (autofocus/exposure hunting) |
| `V3-advancing-4k30.mov` | `ocrbench display --ids <first 10> --seconds 3`, filmed continuously at 40 cm, locked, 30 s (fixture transitions and compression) |
| `V4-handheld-motion-1080p30.mov` | same advancing display, phone **hand-held**, slow deliberate movement, 20 s (motion blur) |

Track A total for three sessions: 225 photos, 12 videos.

## 3. Track B: GGPoker Testing Hub (per session)

All capture happens inside the Testing Hub, with your Tester account, on test tables only. Hard rules:

- No public tables, no real-money tables, no live games, at any time.
- No other real users' account names, chat or private information may appear in any file you keep. If any appears, discard that frame; do not blur it (blurring alters the data).
- Do not capture during any activity outside the authorized scope; do not share the files outside the approved channel.

### What to capture per session
| Item | Count | Details |
|---|---|---|
| **Paired baseline states** | 25 | 25 distinct table states (vary pot size, stacks, number of board cards 0/3/4/5, different names, hole cards where visible). For each state: take the **iPhone photo** (40 cm, yaw 0, room light, AE/AF locked, tripod) and, at the same moment, a **digital screenshot** (native resolution, PNG, no scaling, no cropping). Same state, two images. The digital one is the reference. |
| **Condition matrix** | 20 | Re-show 5 of the states above under 4 conditions, 1 photo each: dist-70, yaw-30, light-dim, light-glare (use the same folder naming as Track A). |
| **Footage** | 2 | 1) `H1-hands-4k30.mov`: tripod, locked, 90-120 s, at least 8 consecutive hands playing out on a test table. 2) `H2-hands-handheld-1080p30.mov`: hand-held, 45 s. For H1 also take a simultaneous screen recording (QuickTime or OBS, lossless or near-lossless, native resolution) named `H1-screen-reference.mov`. |
| **Reference material** | once | UI field inventory (see section 5). |

Track B totals for three sessions: 135 iPhone photos, 75 screenshots, 6 iPhone videos, 3 screen recordings.

## 4. Transfer and file handling

- Transfer by **AirDrop with "All Photos Data" enabled** or by USB cable (Image Capture / Photos export "Unmodified Original"). Do not send through iMessage, WhatsApp, Slack, email or iCloud shared links; they recompress and strip metadata.
- Do not edit, crop, rotate, filter or "enhance" any file. Do not use Photos auto-enhance or Live Photo trimming.
- Keep original file names. They are in the manifest.
- Formats: photos HEIC (as shot), videos MOV (HEVC), screenshots PNG, screen recordings MOV/MP4 at native resolution.

## 5. Ground truth and reference material to supply

Track A: nothing by hand. Ground truth is decoded from each photo and from `fixtures_manifest.json`.

Track B (needed before any evaluation):
1. **Hand history or state export** for each captured Testing Hub state, if the hub provides it (best case). Otherwise a plain text/CSV per image with, for each visible field: seat or field name, text exactly as shown, and whether it is clearly legible.
2. **UI field inventory** (one document, once): client name/version, window size and resolution, theme/language, number formats used (for example `1,250`, `12.5K`, big-blind display), whether player names are anonymized test names, card deck style (2-colour or 4-colour), and a screenshot with every readable field outlined by hand.
3. **Session sheet** (`session.json`, templates in `docs/`): device, iOS version, lens, display and brightness, lighting, mount, AE/AF lock, plus the provenance block (authorization reference, ticket, scope, recorded_by, recording_date, `public_games: false`, `contains_other_users_private_info: false`, `environment: "Testing Hub"`). The validator rejects Track B sessions missing any of this.
4. One **photo of the whole rig** per session (phone on tripod, screen, lamp positions) and the tape measurements.

## 6. How each session is ingested and kept clean

```
ocrbench ingest --src <folder> --session-json session.json --split <train|val|heldout> --dataset datasets
ocrbench validate-dataset --dataset datasets
```
`validate-dataset` fails on: missing provenance, checksum changes, one session in two splits, identical files across splits (leakage), malformed annotations. Heldout sessions are logged every time they are evaluated.

## 7. Order of work

1. Do Track A session `A-train-1` first. It is the cheapest way to find out whether the pipeline, the display fixtures and your shooting routine work, before spending time on Track B.
2. I will report physical-camera numbers for `A-train-1` and the failures. Based on those, we may adjust the shot list (more distances, other lenses) before sessions 2 and 3.
3. Track B `B-train-1` only after the written answers in section 0 are in hand.

## 8. Initial dataset size and when to expand

Pilot: 225 + 135 photos, 18 videos, 75 screenshots, 3 screen recordings. That is small on purpose. It answers: does calibration hold, which OCR engine is best, where do failures cluster. Expand only where measured failures concentrate (for example, glare at yaw 45 on small text), not uniformly.
