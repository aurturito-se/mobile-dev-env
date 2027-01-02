# Changelog — mobile-dev-env

## [v1.1.1] — 2027-01-02

### Sécurité
- Correctifs système Ubuntu dans la couche QA ; base (Flutter, SDK Android) inchangée.

## [v1.1.0] — 2026-12-28

### Ajouts
- Outils QA : `qamonkey` (exploratoire), `qatext` (textes et orthographe), `qaload` (charge), `qafuzz` (cas limites d'API), hunspell fr/en, schemathesis, autocannon, pytest.
- Garde-fou `qaguard` : les outils qui écrivent ou chargent ne visent que localhost, sauf `--allow-host`.
- `qa-selftest`, lancé au build : bloque la publication si un outil ne détecte plus les défauts de `fixture_app`.

### Modifié
- `:latest` = base figée + couche `Dockerfile.qa` ; la base se reconstruit à la demande.

## [v1.0.0] — 2026-10-07
- Image initiale : Flutter, Android SDK, Node, Python, `webqa`.
