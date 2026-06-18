from __future__ import annotations

from flask import Flask, jsonify, request

from backend.decision_engine import evaluate_project

app = Flask(__name__, static_folder="../frontend", static_url_path="/")


@app.get("/")
def serve_index():
    return app.send_static_file("index.html")


@app.get("/api/health")
def health():
    return jsonify({"status": "ok"})


@app.post("/api/evaluate")
def evaluate():
    payload = request.get_json(silent=True) or {}
    result = evaluate_project(payload)
    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
