# BENCHMARKS.md

No physical-camera or Testing Hub benchmark exists yet. Every number below is either **simulated** (this repo) or **secondhand** (reported elsewhere, not reproduced). Simulated numbers do not predict iPhone or GGPoker accuracy.

## Simulated dev goldens (harness v0, 2026-12-03)
Dev fixtures 0-11, 22 software degradation conditions, preprocessing `basic`, Linux x86 2 vCPU (not the M3). No confidence intervals yet (ADR-001 adds them); differences under about 4 points between conditions are not meaningful at this sample size.

| Engine | char acc | exact | complete record | missing | conf. incorrect | conf. AUROC | crop p50/p95/p99 ms | peak RSS MB |
|---|---|---|---|---|---|---|---|---|
| tesseract 5.3.4 | 91.3% | 85.3% | 29.2% | 8.2% | 1.2% | 0.94 | 73 / 88 / 110 | 512 |
| rapidocr-rec 1.2.3 | 96.7% | 85.6% | 11.7% | 6.8% | 2.1% | 0.56 | 12 / 14 / 18 | 355 |

By field kind (exact): amounts 86.1% vs 96.1%; names 84.8% vs 81.6%; ranks 84.7% vs 75.8%.
Full per-condition tables: `results/runs/*/REPORT.md`.

## Secondhand prior results (not reproduced, different data and metrics; not comparable to the table above)
| Study | Condition | Result |
|---|---|---|
| PokerScribe, Apple Vision, physical iPhone, generic tokens | three uncontrolled runs | 63.6-72.1% correct, 13.2-24.1% missing |
| OCRpoker synthetic, 8 interface families | clean / degraded + GT geometry / degraded + detected geometry | Tesseract 83.4 / 21.4 / 3.7%; RapidOCR 67.9 / 17.6 / 5.3% |
