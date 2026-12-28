#!/opt/venv/bin/python
"""qatext : contrôle du texte affiché (variables non remplacées, orthographe).

FAIL seulement sur les variables non remplacées ou erreurs d'encodage ; les mots inconnus
de hunspell sont des SUSPECTS à relire (noms propres, jargon).
"""
import argparse
import json
import re
import subprocess
import sys

BROKEN = {
    "variable non remplacée": r"\{\{?\s*[A-Za-z_][\w.]*\s*\}?\}|\$\{[^}]*\}|%[sd]\b|%\([\w]+\)s",
    "valeur technique affichée": r"\b(undefined|NaN|None|null)\b|\[object \w+\]",
    "encodage cassé": r"Ã[©¨ ª´®§]|â€™|\ufffd",
}


def analyse(text: str) -> list[dict]:
    found = []
    for label, pattern in BROKEN.items():
        for m in re.finditer(pattern, text):
            ctx = text[max(0, m.start() - 30):m.end() + 30].replace("\n", " ")
            found.append({"type": label, "match": m.group(0), "context": ctx})
    return found


def misspelled(text: str, lang: str) -> list[str]:
    words = sorted({w for w in re.findall(r"[^\W\d_]{3,}(?:['’-][^\W\d_]+)*", text) if not w.isupper()})
    dicts = {"fr": "fr_FR,en_US", "en": "en_US"}[lang]
    run = subprocess.run(["hunspell", "-d", dicts, "-i", "utf-8", "-l"], input="\n".join(words),
                         capture_output=True, text=True, check=True)
    return sorted(set(run.stdout.split()))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("urls", nargs="+")
    ap.add_argument("--lang", choices=["fr", "en"], default="fr")
    args = ap.parse_args()
    from playwright.sync_api import sync_playwright

    pages = []
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox"])
        page = browser.new_page()
        for url in args.urls:
            response = page.goto(url, wait_until="networkidle", timeout=30000)
            text = page.inner_text("body")
            pages.append({"url": url, "status": response.status if response else None,
                          "defects": analyse(text)[:50], "suspect_words": misspelled(text, args.lang)[:100]})
        browser.close()
    failed = any(pg["defects"] or (pg["status"] or 0) >= 400 for pg in pages)
    print(json.dumps({"verdict": "FAIL" if failed else "PASS", "pages": pages}, ensure_ascii=False, indent=2))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
