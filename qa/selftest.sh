#!/bin/bash
# Auto-test des outils QA contre une application volontairement boguée.
# Chaque outil doit échouer (ou réussir) pour la BONNE raison : code retour ET message.
QA_DIR=${QA_DIR:-/usr/local/lib/qa}
URL=http://127.0.0.1:8765
uvicorn --app-dir "$QA_DIR" fixture_app:app --port 8765 >/tmp/fixture.log 2>&1 &
pid=$!
trap 'kill $pid 2>/dev/null' EXIT
for _ in $(seq 30); do curl -sf $URL/ >/dev/null && break; sleep 1; done

fail=0
expect() {  # code_attendu motif_attendu commande...
    local want=$1 pattern=$2; shift 2
    "$@" >/tmp/qa-selftest.log 2>&1; local got=$?
    if [ "$got" -ne "$want" ] || ! grep -q -- "$pattern" /tmp/qa-selftest.log; then
        echo "KO (code $got, attendu $want, motif '$pattern') : $*"; tail -20 /tmp/qa-selftest.log; fail=1
    else
        echo "OK : $*"
    fi
}
expect 1 "titre vide" qamonkey $URL/ --seconds 20 --seed 7 --out /tmp/qa-selftest
expect 1 "variable non remplacée" qatext $URL/
expect 0 '"verdict": "PASS"' qaload $URL/ --seconds 3
expect 1 "Server error" qafuzz $URL/openapi.json
expect 1 "REFUS" qaload http://example.com/
expect 0 "usage" webqa --help
exit $fail
