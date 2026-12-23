import os
import psycopg
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4096
DSN = os.environ["DATABASE_URL"]

def connect():
    return psycopg.connect(DSN, connect_timeout=3)

def init_db():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS swaggers (
            name TEXT PRIMARY KEY, swag BIGINT NOT NULL DEFAULT 0
            CHECK (swag >= 0))""")
        db.execute("CREATE INDEX IF NOT EXISTS swag_rank ON swaggers (swag DESC, name)")

@app.get("/")
def index():
    return render_template("index.html")

@app.get("/health")
def health():
    try:
        with connect() as db:
            db.execute("SELECT 1 FROM swaggers LIMIT 1")
        return {"ok": True}
    except psycopg.Error:
        return {"ok": False}, 503

@app.get("/api/top")
def top():
    with connect() as db:
        rows = db.execute("SELECT name, swag FROM swaggers ORDER BY swag DESC, name LIMIT 10").fetchall()
    return jsonify([{"name": name, "swag": swag} for name, swag in rows])

@app.get("/api/score")
def get_score():
    name = request.args.get("name", "").strip()
    if not 1 <= len(name) <= 24:
        return {"error": "Invalid name"}, 400
    with connect() as db:
        row = db.execute("SELECT swag FROM swaggers WHERE name = %s", (name,)).fetchone()
    return {"swag": row[0] if row else 0}

@app.post("/api/swag")
def swag():
    data = request.get_json(silent=True) or {}
    if not isinstance(data, dict):
        return {"error": "Invalid request"}, 400
    name = data.get("name")
    amount = data.get("amount", 1)
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 24:
        return {"error": "Введите имя (1–24 символа)"}, 400
    if type(amount) is not int or not 1 <= amount <= 100:
        return {"error": "Invalid amount"}, 400
    name = name.strip()
    with connect() as db:
        score = db.execute("""INSERT INTO swaggers (name, swag) VALUES (%s, %s)
            ON CONFLICT (name) DO UPDATE SET swag = swaggers.swag + EXCLUDED.swag
            RETURNING swag""", (name, amount)).fetchone()[0]
    return {"name": name, "swag": score}

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8080)
