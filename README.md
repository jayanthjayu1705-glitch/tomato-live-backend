# Tomato Live — Order Dispatch & Live Tracking Backend

A FastAPI, PostgreSQL (Neon), Redis (Upstash), and Gemini AI food delivery backend with a live Leaflet.js frontend (**Tomato Land**).

## Key Features
- **M1 Auth & Roles:** JWT authentication for `customer`, `restaurant`, `rider`, and `admin` roles.
- **M2 State Machine & Idempotency:** Strict transitions (`PLACED → ACCEPTED → READY → PICKED_UP → DELIVERED`) and `Idempotency-Key` order creation.
- **M3 Rider Locations:** High-frequency GPS pings stored in Redis GEO with a 60-second online TTL.
- **M4 Async Dispatch Worker:** Queue-driven background worker offering orders to the nearest available rider with a 30-second expiry and row-level locking (`SELECT ... FOR UPDATE`).
- **M5 Live Tracking & ETA:** Real-time SSE tracking at `GET /api/orders/{id}/track` (and `/stream`) with live distance and ETA.
- **M6 Signed Payment Webhooks:** HMAC-SHA256 signature verification, replay protection, and idempotent processing at `POST /api/payments/webhook`.
- **M7 Grounded AI Support & Ops:** `POST /api/support/ask` and `GET /api/ops/delayed` grounded strictly in live DB + Redis facts.

## API Docs
- Interactive Swagger UI: `/docs`
- Health check: `/health`

## Local Run
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload