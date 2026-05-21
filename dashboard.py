from flask import Flask, render_template, jsonify
from pathlib import Path
import json

app = Flask(__name__)

NOTES_FILE = Path(__file__).parent / "notes.json"

def load_notes():
    if NOTES_FILE.exists():
        return json.loads(NOTES_FILE.read_text())
    return {}

@app.route("/")
def index():
    notes = load_notes()
    citations = {k: v for k, v in notes.items() if 'citation' in v.get('tags', [])}
    return render_template("index.html", notes=notes, citations=citations)

@app.route("/api/notes")
def api_notes():
    return jsonify(load_notes())

if __name__ == "__main__":
    app.run(debug=True, port=5000)