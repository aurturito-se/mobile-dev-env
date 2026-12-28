"""Application volontairement boguée : prouve que les outils QA détectent les défauts."""
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI()

PAGE = """<!doctype html><html lang="fr"><meta charset="utf-8"><title>Recettes</title>
<h1>Recettes</h1><p>Bonjour {user_name}, total : undefined. Une recete enregistrée.</p>
<input id="titre" name="titre" placeholder="Titre">
<button onclick="save()">Enregistrer</button>
<script>
function save() {
  const t = document.getElementById('titre').value;
  if (!t.trim()) { throw new Error('titre vide non géré'); }
  fetch('/recettes?portions=0', {method: 'POST'});
}
</script></html>"""


@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE


@app.post("/recettes")
def create(portions: int):
    return {"par_portion": 1000 / portions}  # bogue : portions = 0
