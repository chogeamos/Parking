# K.PARKING - Smart Parking System (Flask)

This is a ready-to-deploy minimal implementation of the **K.PARKING** system described in the uploaded PDF.
It includes:
- USSD-like menu simulation endpoint
- MPESA STK push simulation endpoint (stub for testing)
- Enforcement officer endpoints (manual and automatic scan simulation)
- SQLite database for persistence
- Simple admin web UI to view active/expired parking
- Dockerfile and docker-compose for deployment

## Run locally (recommended)

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export FLASK_APP=app.py
flask run --host=0.0.0.0 --port=5000
```

## With Docker
```bash
docker build -t k-parking:latest .
docker run -p 5000:5000 k-parking:latest
```

## Project structure
- app.py - main Flask app
- models.py - DB helper (SQLite)
- templates/ - admin HTML pages
- static/ - static assets
- requirements.txt - Python deps
- Dockerfile, docker-compose.yml

## Notes
- MPESA integration is simulated. Replace `/mpesa/stkpush` stub with real integration when ready.
- USSD is represented by HTTP endpoints for testing; connect to a USSD gateway in production.
