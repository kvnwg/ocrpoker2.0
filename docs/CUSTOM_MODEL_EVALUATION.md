# Custom model or keep tuning general engines? (2026-12-04)

Question from Kevin: should we introduce a specialised model now, given the goal of near-perfect reads of authorized offline Testing Hub footage in the shortest development time? Status labels follow CLAUDE.md. Estimates are marked as estimates; measured numbers point to RESEARCH_LOG.

## Short answer

Yes, build it in parallel now, as a small hybrid, but decide on evidence from Testing Hub footage. The interface is the best possible case for a specialised model: a handful of fixed fonts in fixed places, a small character set, and card faces that are fixed images. General engines spend their capacity on everything else. The proof of concept below (PoC section) checks the one thing that can be checked without GGPoker footage: whether a tiny model trained only on generated images reads real iPhone frames.

## Options compared

| Option | What it is | Expected accuracy on fixed UI text (estimate) | Data needed | Effort | Inference on a Mac CPU |
|---|---|---|---|---|---|
| A. General engines, tuned | Tesseract / Apple Vision / RapidOCR plus crops, grammar, routing | Pilot-0 video: 98.7% table fields (tesseract); misses concentrated in commas, single glyphs and small text | none | hours per fix, diminishing | 14-60 ms per field |
| B. Lightweight classifiers | Card rank and suit as a 13-way and 4-way classifier, or template matching against the clean screen recording | near 100% on sharp frames (fixed sprites) | 50-200 crops per class, all automatic | half a day | under 1 ms |
| C. Small recogniser from scratch | CRNN + CTC, about 2M parameters, for names and amounts | high 99s per field once trained on the right font and real camera crops (estimate; PoC measures the transfer) | 20-50k synthetic crops (free) plus 1-3k real auto-labelled crops | 1-2 days | a few ms per field (PoC measures) |
| D. Fine-tune a pretrained recogniser | PP-OCR rec, TrOCR-small, or Tesseract LSTM fine-tune | similar to C, needs less data | 1-3k real crops | 2-4 days (heavier tooling; TrOCR is slow on CPU) | 5-100+ ms |
| E. Hybrid (recommended) | B for cards, C for names and amounts, a general engine as second opinion; accept on agreement or high confidence, otherwise vote across video frames, otherwise abstain | best silent-error rate of the options | as B + C | 2-3 days after the first recording | under 10 ms per field |

Cheap non-model levers that stack with any option, and should come first because they cost hours:
- Fixed crops from a Testing Hub layout profile (removes detection errors).
- Name lexicon per table: player names do not change during a session, so after a few frames names become a choice from a short list. This turns the hardest field into a classification.
- Amount grammar (digits, separators, K/M suffixes as GGPoker shows them) and consistency checks (pot and stacks change by bets).
- Majority vote across video frames: a field that holds still for one second gives about 30 reads.

## Training data and automation

- Synthetic: render text in the interface's fonts with random strings and simulated camera effects. Free and unlimited, but needs the font. If GGPoker's fonts cannot be identified, glyphs can be cut from the screen recording.
- Real, automatic: the screen recording plus calibration card gives a label for every field in every camera frame (ROADMAP step 2). Expected manual share: only frames where the clean-screen read and the hand history disagree, estimate under 1%.
- Held-out: a separate Testing Hub recording never used for training or tuning (CLAUDE.md).

## Cost

No paid compute. Training the PoC model takes about 30-45 minutes on 4 cloud CPUs; an Apple Silicon Mac should be similar or faster. Development effort is dominated by the labelling pipeline (needed anyway to measure anything) rather than the model.

## Proof of concept run today (RESEARCH_LOG E022)

PENDING

## Smallest proof of concept on GGPoker (proposed)

1. Record two separate Testing Hub sessions with the rig plus screen recording: dev (20-30 min) and validation (10 min, never used for training).
2. Auto-label both.
3. Train C on synthetic plus dev crops; template-match cards from dev.
4. Score on validation, paired by hand (cluster): baseline (best general engine with the same crops and grammar) vs custom vs hybrid E. Report exact match, silent-error rate at matched coverage, ms per field.
5. Decision rule: adopt the custom path if its exact match beats the baseline with non-overlapping 95% intervals, or it halves the silent-error rate at the same coverage. Otherwise stay with general engines plus the cheap levers.

Cost: about one hour of Kevin's time for the recordings and 2-3 days of development, no money.
