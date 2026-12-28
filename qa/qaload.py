#!/opt/venv/bin/python
"""qaload : test de charge court (autocannon). Instance de test uniquement."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, "/usr/local/lib/qa")
from qaguard import check_target  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("url")
    ap.add_argument("--connections", type=int, default=10)
    ap.add_argument("--seconds", type=int, default=15)
    ap.add_argument("--allow-host", action="append", default=[])
    args = ap.parse_args()
    check_target(args.url, args.allow_host)
    # Bornes volontaires : le VPS (4 CPU) héberge aussi la production.
    connections = max(1, min(args.connections, 100))
    seconds = max(1, min(args.seconds, 60))
    run = subprocess.run(["autocannon", "--json", "-c", str(connections), "-d", str(seconds), args.url],
                         capture_output=True, text=True, timeout=seconds + 60)
    if run.returncode:
        print(run.stderr[-2000:])
        return 2
    r = json.loads(run.stdout)
    bad = r["errors"] + r["timeouts"] + r["non2xx"]
    print(json.dumps({"verdict": "FAIL" if bad or not r["2xx"] else "PASS", "url": args.url,
                      "connections": connections, "seconds": seconds, "requests": r["requests"]["total"],
                      "req_per_s": r["requests"]["average"], "latency_ms_p50": r["latency"]["p50"],
                      "latency_ms_p99": r["latency"]["p99"], "errors": r["errors"],
                      "timeouts": r["timeouts"], "non2xx": r["non2xx"]}, indent=2))
    return 1 if bad or not r["2xx"] else 0


if __name__ == "__main__":
    sys.exit(main())
