# LIMITATIONS.md

1. **No physical-camera result exists, and none can be imported.** Every number in BENCHMARKS.md comes from software-degraded synthetic frames. It shows the harness works and ranks engines under controlled artefacts; it does not predict iPhone or Testing Hub accuracy. Earlier physical runs (PokerScribe) were not accessible.
2. **Simulated degradations are crude.** Glare is an additive blob, moire is a resampled stripe grid, blur is Gaussian. Real iPhone processing (Smart HDR, Deep Fusion, sharpening, noise reduction, lens correction) is not modelled and can help or hurt text.
3. **Fixtures are not the GGPoker UI.** Font (DejaVu), layout and colours are generic. Engine ranking on fixtures may not hold on real UI text.
4. **Suit recognition is not implemented.** Suits are rendered and labelled but not scored. Rank only.
5. **Resource numbers are from a 2 vCPU x86 Linux sandbox**, not the M3 with 8 GB. Latency and memory must be re-measured on the Mac. GPU/Neural Engine utilization is not measured.
6. **Apple Vision and PaddleOCR are not benchmarked.** Adapters exist; Apple Vision is untested code.
7. **Earlier PokerScribe and OCRpoker code was never audited** (access declined). The harness may duplicate or underperform existing work; their reported results are secondhand.
8. **Single font size, one fixture layout, one language** in the generated fixtures.
9. **Dev and held-out fixtures differ in text pool and ids only**, not in rendering. The simulated generalization gap measures text-content overfit, not camera or session generalization.
10. **No annotation GUI.** Testing Hub annotation is by JSON or hand-history export.
11. **Live (real-time) capture is implemented but unvalidated.** The pilot uses file transfer from the native Camera app.
12. **Localization requires three visible fiducials.** Testing Hub frames have none: they still go through the legacy annotation path, and localization loss on them is unmeasured until a marker-free localizer exists (deferred M3). On fixtures the localization loss is near zero by construction, which says nothing about the Testing Hub.
13. Memory for subprocess engines is sampled (10 ms) plus a cumulative child high-water mark; short-lived peaks can be missed.
14. **Bootstrap intervals cover fixture-to-fixture variation only.** Simulated runs use 12 fixtures under a fixed set of conditions; intervals do not include session-to-session or display-to-display variation, which needs several physical sessions.
15. **The calibration comparison is simulated.** It shows which methods can work; it does not choose one.
16. **Ladder sizes are DejaVu em sizes on generated cards.** Converting to the Testing Hub needs its real font and pixel sizes (UI field inventory, protocol section 5).
17. **Raw photos are not in git.** Datasets live on Kevin's machine; `index.jsonl` checksums make copies verifiable.
18. **Apple Vision has never run.** It is the strongest candidate on Apple hardware according to the secondhand report, but this repository has no measurement of it.
