"""M0 acceptance: the frozen v0 golden runs are present and byte-identical."""
import hashlib
from pathlib import Path

RUNS = Path(__file__).resolve().parents[1] / "results" / "runs"


def test_goldens_intact():
    lines = [l for l in (RUNS / "GOLDENS.sha256").read_text().splitlines() if l.strip()]
    assert len(lines) == 8
    for line in lines:
        digest, rel = line.split(maxsplit=1)
        rel = rel.strip().lstrip("*")
        assert hashlib.sha256((RUNS / rel).read_bytes()).hexdigest() == digest, rel
