#!/opt/venv/bin/python
"""qafuzz : cas limites d'API générés depuis le schéma OpenAPI (schemathesis).

Envoie de vraies requêtes d'écriture : instance de test uniquement.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, "/usr/local/lib/qa")
from qaguard import check_target  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("schema_url", help="ex. http://127.0.0.1:8000/openapi.json")
    ap.add_argument("--max-examples", type=int, default=30)
    ap.add_argument("--allow-host", action="append", default=[])
    args = ap.parse_args()
    check_target(args.schema_url, args.allow_host)
    parts = urlsplit(args.schema_url)
    # --url impose la cible : un champ « servers » du schéma ne doit pas renvoyer vers la production.
    cmd = [shutil.which("schemathesis") or "schemathesis", "run", args.schema_url,
           "--url", f"{parts.scheme}://{parts.netloc}",
           "--checks", "not_a_server_error",
           "--max-examples", str(max(1, min(args.max_examples, 200))),
           "--request-timeout", "10", "--max-redirects", "0", "--no-color"]
    return subprocess.run(cmd, timeout=900).returncode


if __name__ == "__main__":
    sys.exit(main())
