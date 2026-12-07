# Testing Hub recording session (iPhone video plus screen recording)

Purpose: footage for ROADMAP steps 1-2. The screen recording is the answer key; the iPhone video is what we read. `ocrbench align` lines them up in time and space using the sync screen shown at the start and end. Testing Hub material is confidential: it stays out of git, in `sessions/`, under RA-2026-001.

Two recordings, on different days or at least different tables:
- `TH-dev-1`: 20-30 minutes. Used for building and tuning.
- `TH-val-1`: about 10 minutes. Used only for the final score, never for tuning.

## Once, before the first session

- iPhone: Settings > Camera > Record Video > **4K at 30 fps**, **HDR Video off**. Settings > Camera > Formats: Most Compatible is fine.
- iPhone: turn on a Focus mode (Do Not Disturb) so no notification banners appear.
- Computer: True Tone and Night Shift off, auto-brightness off, brightness fixed at 75-100%. Do Not Disturb on, so no notifications land in the screen recording.
- Text size rule: on the screen, the height of the digits in the stack amounts should be at least the lens distance divided by 140 (60 cm: at least 4.3 mm). If they are smaller, move the tripod closer or make the Testing Hub window bigger.

## Every recording

1. Open the Testing Hub program and size its window the way you will use it. Put the tripod square to the screen with the whole screen in frame.
2. On the iPhone, open Camera in Video mode, tap and hold on the Testing Hub window until AE/AF LOCK appears, then **start recording**.
3. On the computer, press Cmd+Shift+5, choose **Record Entire Screen**, click the screen the iPhone is filming, then **Record**. In Options, leave the microphone off.
4. In a terminal: `ocrbench sync-screen` (about 6 seconds: a grid of black squares, then black/white flashes). Do not move anything from here on.
5. First session only, a 20-second check of the whole chain with known answers: `ocrbench display --ids "0-2,ladder:0" --seconds 4`.
6. Switch to the Testing Hub and work through its test tables for the planned time. Leave the tripod alone. Moving or resizing the Testing Hub window is fine.
7. End: `ocrbench sync-screen` again.
8. Stop the screen recording (the stop button in the menu bar), then stop the iPhone recording.

## Files

Put both files in one folder per recording, for example:

```
sessions/TH-dev-1/camera.mov     (from the iPhone, AirDrop to the computer)
sessions/TH-dev-1/screen.mov     (the screen recording, from the Desktop)
```

Then check the alignment:

```
ocrbench align --camera sessions/TH-dev-1/camera.mov --screen sessions/TH-dev-1/screen.mov --out sessions/TH-dev-1/align
```

It prints the time offset, the marker fit, and how far the camera moved between start and end (should be under 2 screen pixels), and writes side-by-side check images. If it says the camera moved, the session is still usable for the first part; tell Claude.

## Not allowed in the footage

Anything outside the Testing Hub: other programs with personal information, email, messages, other accounts. If something like that appears, note the time so those frames are cut before anything is processed.
