# LIMITATIONS.md

1. **No physical-camera result exists.** Every number in BENCHMARKS.md comes from software-degraded synthetic frames. It shows the harness works and ranks engines under controlled artefacts; it does not predict iPhone or Testing Hub accuracy.
2. **Simulated degradations are crude.** Glare is an additive blob, moire is a resampled stripe grid, blur is Gaussian. Real iPhone processing (Smart HDR, Deep Fusion, sharpening, noise reduction, lens correction) is not modelled and can help or hurt text.
3. **Fixtures are not the GGPoker UI.** Font (DejaVu), layout and colours are generic. Engine ranking on fixtures may not hold on real UI text.
4. **Suit recognition is not implemented.** Suits are rendered and labelled but not scored. Rank only.
5. **Resource numbers are from a 2 vCPU x86 Linux sandbox**, not the M3 with 8 GB. Latency and memory must be re-measured on the Mac. GPU/Neural Engine utilization is not measured.
6. **Apple Vision and PaddleOCR are not benchmarked.** Adapters exist; Apple Vision is untested code.
7. **Earlier PokerScribe code was never audited** (not provided). The harness may duplicate or underperform existing work.
8. **Single font size, one fixture layout, one language** in the generated fixtures.
9. **Dev and held-out fixtures differ in text pool and ids only**, not in rendering. The simulated generalization gap measures text-content overfit, not camera or session generalization.
10. **No annotation GUI.** Testing Hub annotation is by JSON or hand-history export.
11. **Live (real-time) capture is implemented but unvalidated.** The pilot uses file transfer from the native Camera app.
12. **Calibration requires three visible fiducials** on controlled fixtures. Testing Hub frames have none and rely on manual polygons, so the calibration results do not transfer to them.
13. Memory for subprocess engines is sampled (10 ms) plus a cumulative child high-water mark; short-lived peaks can be missed.
