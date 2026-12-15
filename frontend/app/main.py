import os

import requests
from flask import Flask, redirect, render_template, request, url_for

# Adresse de l'API : http://api:8000 dans Docker Compose et Docker Swarm
API_URL = os.getenv("API_URL", "http://localhost:8000")

app = Flask(__name__)


def call_api(method: str, path: str, **kwargs):
    """Appelle l'API ; renvoie None si elle est injoignable ou en erreur."""
    try:
        resp = requests.request(method, f"{API_URL}{path}", timeout=3,
                                **kwargs)
        resp.raise_for_status()
        return resp
    except requests.RequestException as exc:
        app.logger.error("Appel API impossible : %s", exc)
        return None


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def index():
    resp = call_api("GET", "/api/todos")
    todos = resp.json() if resp else []
    error = None if resp else "L'API est injoignable pour le moment."
    return render_template("index.html", todos=todos, error=error)


@app.post("/add")
def add():
    title = request.form.get("title", "").strip()
    if title:
        call_api("POST", "/api/todos", json={"title": title})
    return redirect(url_for("index"))


@app.post("/toggle/<int:todo_id>")
def toggle(todo_id: int):
    call_api("PATCH", f"/api/todos/{todo_id}")
    return redirect(url_for("index"))


@app.post("/delete/<int:todo_id>")
def delete_todo(todo_id: int):
    call_api("DELETE", f"/api/todos/{todo_id}")
    return redirect(url_for("index"))
