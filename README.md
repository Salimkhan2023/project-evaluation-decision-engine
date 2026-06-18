# Go/No-Go Decision Support App

A production-style Flask + vanilla JS application for evaluating projects with a transparent, explainable decision engine.

## Project structure

```text
go-no-go-app/
├── backend/
│   ├── app.py
│   ├── decision_engine.py
│   └── __init__.py
├── frontend/
│   ├── index.html
│   ├── script.js
│   └── style.css
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m backend.app
```

Open [Local App](http://localhost:5000)

## Run with Docker

```bash
docker build -t go-no-go-app .
docker run -p 5000:5000 go-no-go-app
```

or

```bash
docker-compose up --build
```

## API example

```bash
curl -X POST http://localhost:5000/api/evaluate   -H "Content-Type: application/json"   -d '{
    "project_name": "Alpha Expansion",
    "project_type": "product",
    "expected_cost": 500000,
    "expected_revenue": 700000,
    "duration_years": 3,
    "strategic_alignment": "High",
    "risk_level": "Medium",
    "is_strategic_override": false,
    "capacity_ok": true
  }'
```
