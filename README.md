# mobile-dev-env
Conteneur de développement mobile (Flutter stable, Android SDK 34-36, JDK 17, Node, Python, xvfb, gh, outils glTF/images).
Image : ghcr.io/aurturito-se/mobile-dev-env:latest — déployée en stack Portainer inline, accès via `portainer_exec_container`.
Volumes : /workspace (projets), /cache (pub + gradle).
Pas d'émulateur Android (pas de /dev/kvm sur le VPS) : tests unitaires, goldens, analyse, builds APK/web.

## QA web / PC (unifié)
Playwright (chromium, firefox, webkit dans /opt/pw-browsers), axe-core, lighthouse, commande `webqa` (qa/webqa.py).

- `qamonkey URL` : clics et saisies limites au hasard (rejouable avec `--seed`).
- `qatext URL…` : variables non remplacées, encodage, mots suspects (fr/en).
- `qaload URL` : charge courte (100 connexions, 60 s au plus).
- `qafuzz URL/openapi.json` : cas limites d'API.
- `qamonkey`, `qaload`, `qafuzz` : instance de test uniquement (localhost, ou `--allow-host`).
- Outils MCP correspondants : `qa_*` du mcp-hub. Image : `Dockerfile.qa` par-dessus la base. Voir skill `mobile-dev-container`.
