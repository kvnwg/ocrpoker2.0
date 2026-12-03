# CLAUDE.md: OCRPoker 2.0 working rules

Goal: measurable, reproducible recognition performance on actual iPhone camera imagery of controlled displays and of the authorized GGPoker Testing Hub. Synthetic and digital-screenshot results are supporting evidence only.

## Research boundary (non-negotiable)
- Poker-specific testing happens only inside the GGPoker **Testing Hub**, under RA-2026-001 / ticket SUP-2026-847291-TRX (window 2026-12-03 to 2027-06-03; confirm the executed document is on file).
- Public games are excluded. No public gameplay, no live play, no strategic recommendations from this repository, ever.
- No other users' accounts or private information. Discard any frame showing them.
- Scope changes need new written approval from GGPoker. Do not widen scope on your own.
- Controlled display fixtures (`ocrbench`) are the continuous physical-camera testbed; Testing Hub footage is for platform-specific offline evaluation.
- Do not extrapolate synthetic or fixture results to GGPoker recognition accuracy.

## Engineering rules
- No external LLM API calls. Local inference only. No paid compute without explicit approval from Kevin.
- Audit before replacing. Preserve existing OCR/calibration code when it exists (see AUDIT.md: repo started empty).
- No architectural rewrites without a ledger entry. Recognition, calibration, degradation, quality, evaluation stay independent modules.
- Every result is labelled one of: `simulated`, `physical-controlled-fixture`, `physical-testing-hub`. Every claim in docs is labelled **implemented**, **simulated-validated**, or **physically validated**.
- Preprocessing enters the default pipeline only if it improves held-out results.
- Held-out data is never used for tuning. Every held-out evaluation is logged (`results/heldout_log.jsonl`).
- Do not train a custom model until baselines show existing engines plus preprocessing are insufficient.
- Raise blockers once, concisely, then continue independent work. Do not re-ask about routine decisions inside scope.
- Style: no em dashes in any text written for Kevin.

## Commands
- `pip install -e .` then `pytest -q` (27+ tests; must stay green)
- `ocrbench sim-benchmark --engine tesseract --split dev --n 12 --out results/runs/<name>`
- `ocrbench eval-session --engine <e> --session datasets/physical/<id> --out results/runs/<name>`
- `ocrbench validate-dataset`
