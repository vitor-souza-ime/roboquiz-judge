"""Reconstruct the byte-identical v3 raw JSON from the five repository parts."""
from pathlib import Path
import hashlib, json
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "benchmark_v3"
SHA256 = "7648a696b6942544a6372e6320772576108ea28d388a0aab32f847aaa511ba27"
def restore():
    target = DATA / "results.json"
    if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() == SHA256:
        return target
    parts = [DATA / "raw_parts" / f"part_{i:02d}.txt" for i in range(1,6)]
    raw = b"\n".join(p.read_bytes() for p in parts)
    assert hashlib.sha256(raw).hexdigest() == SHA256, "Raw JSON checksum mismatch"
    obj = json.loads(raw)
    assert len(obj["rows"]) == 300 and len(obj["controls"]) == 90
    target.write_bytes(raw)
    return target
if __name__ == "__main__":
    print("Verified and restored:", restore())
