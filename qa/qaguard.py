"""Garde-fou des outils QA destructifs (monkey, fuzz API, charge).

Le conteneur voit les services de production sur le réseau Docker : par défaut seule
une application lancée DANS le conteneur (localhost) est acceptée. Une instance de test
distante doit être nommée explicitement avec --allow-host.
"""
import sys
from urllib.parse import urlsplit

LOCAL = {"localhost", "127.0.0.1", "::1", "0.0.0.0"}


def check_target(url: str, allow_hosts: list[str] | None = None) -> str:
    parts = urlsplit(url)
    host = (parts.hostname or "").lower()
    if parts.scheme not in ("http", "https") or not host:
        sys.exit(f"REFUS : URL http(s) invalide : {url}")
    if host not in LOCAL and host not in {h.lower() for h in allow_hosts or []}:
        sys.exit(f"REFUS : {host} n'est pas local. Test destructif réservé à une instance de test : "
                 f"lancer l'app dans le conteneur, ou confirmer avec --allow-host {host}.")
    return host
