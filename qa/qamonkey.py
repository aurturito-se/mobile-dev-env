#!/opt/venv/bin/python
"""qamonkey : test exploratoire automatisé (clics et saisies limites au hasard).

Rejouable avec la même --seed. Relève les exceptions JS, erreurs console et réponses 5xx,
avec les dernières actions qui les précèdent. Instance de test uniquement.
"""
import argparse
import json
import random
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, "/usr/local/lib/qa")
from qaguard import check_target  # noqa: E402

VALUES = ["", "   ", "0", "-1", "999999999999", "é à ç œ €", "a" * 5000,
          "<script>x</script>", "' OR '1'='1", "😀🔥", "1e309", "null"]
SELECTOR = "button, a[href], input, textarea, select, [role=button], [onclick]"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("url")
    ap.add_argument("--seconds", type=int, default=60)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--allow-host", action="append", default=[])
    ap.add_argument("--out", default="/workspace/qa-report/monkey")
    args = ap.parse_args()
    check_target(args.url, args.allow_host)
    from playwright.sync_api import sync_playwright

    seed = args.seed if args.seed is not None else random.randrange(10**6)
    rng = random.Random(seed)
    origin = urlsplit(args.url).netloc
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    actions, findings, seen = [], [], set()

    def report(kind, text):
        key = (kind, text[:200])
        if key in seen:
            return
        seen.add(key)
        findings.append({"type": kind, "message": text[:500], "after_actions": actions[-5:]})

    def guard(route):
        req = route.request
        # Ni navigation ni écriture hors de l'instance testée.
        if urlsplit(req.url).netloc != origin and (req.is_navigation_request() or req.method != "GET"):
            return route.abort()
        return route.continue_()

    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox"])
        page = browser.new_page()
        page.route("**/*", guard)
        page.on("pageerror", lambda e: report("exception_js", str(e)))
        page.on("console", lambda m: m.type == "error" and report("console", m.text))
        page.on("response", lambda r: r.status >= 500 and report("http_5xx", f"{r.status} {r.url}"))
        page.on("dialog", lambda d: d.dismiss())
        page.goto(args.url, timeout=30000)
        end = time.time() + max(1, min(args.seconds, 600))
        while time.time() < end:
            try:
                if urlsplit(page.url).netloc != origin:
                    page.goto(args.url, timeout=15000)
                els = [e for e in page.query_selector_all(SELECTOR) if e.is_visible() and e.is_enabled()]
                if not els or rng.random() < 0.05:
                    actions.append("retour à l'accueil")
                    page.goto(args.url, timeout=15000)
                    continue
                el = rng.choice(els)
                tag, kind, label = el.evaluate(
                    "e => [e.tagName.toLowerCase(), e.type || '', (e.innerText || e.name || e.id || '').slice(0, 40)]")
                if tag in ("input", "textarea") and kind not in ("button", "submit", "checkbox", "radio", "file"):
                    value = rng.choice(VALUES)
                    actions.append(f"saisie {label!r} = {value[:30]!r} ({len(value)} car.)")
                    el.fill(value, timeout=1000)
                else:
                    double = rng.random() < 0.15
                    actions.append(f"{'double-clic' if double else 'clic'} {tag} {label!r}")
                    (el.dblclick if double else el.click)(timeout=1000)
                page.wait_for_timeout(rng.choice([0, 50, 200]))
            except Exception as exc:  # élément disparu ou recouvert : on continue
                if "crash" in str(exc).lower():
                    report("crash", str(exc))
                    break
        page.wait_for_timeout(500)
        page.screenshot(path=str(out / "final.png"))
        browser.close()

    verdict = "FAIL" if findings else "PASS"
    result = {"verdict": verdict, "url": args.url, "seed": seed, "actions": len(actions),
              "findings": findings[:50], "screenshot": str(out / "final.png")}
    (out / "report.json").write_text(json.dumps(result, ensure_ascii=False, indent=2))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
