import asyncio
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from app import models  # noqa: F401
from app.database import Base, engine
from app.redis_client import redis_client
from app.routers import auth, eval as eval_router, orders, payments, riders, support, tracking
from app.worker import dispatch_loop, timeout_loop
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Start async background dispatch workers + 30s offer timeout watcher
    tasks = [
        asyncio.create_task(dispatch_loop(1)),
        asyncio.create_task(dispatch_loop(2)),
        asyncio.create_task(timeout_loop()),
    ]
    yield
    for t in tasks:
        t.cancel()
    await asyncio.gather(*tasks, return_exceptions=True)
    await engine.dispose()
    await redis_client.aclose()


app = FastAPI(
    title="Tomato Live Backend",
    version="1.0.0",
    description="Order dispatch, live tracking, payments, and grounded AI support API.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"code": exc.status_code, "message": exc.detail}},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": 422,
                "message": "Validation error",
                "details": exc.errors(),
            }
        },
    )


app.include_router(auth.router)
app.include_router(eval_router.router)
app.include_router(orders.router)
app.include_router(payments.router)
app.include_router(riders.router)
app.include_router(tracking.router)
app.include_router(support.router)
app.include_router(support.ops_router)


@app.get("/health")
async def health_check():
    async with engine.connect() as conn:
        await conn.execute(text("SELECT 1"))
    pong = await redis_client.ping()
    return {"status": "ok", "postgres": "connected", "redis": pong}
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


@app.get("/", include_in_schema=False)
async def serve_frontend_home():
    index_file = FRONTEND_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return {"message": "frontend/index.html not found yet. Check folder placement!"}


@app.get("/styles.css", include_in_schema=False)
async def serve_frontend_css():
    css_file = FRONTEND_DIR / "styles.css"
    if not css_file.exists():
        raise HTTPException(status_code=404, detail="styles.css not found")
    return FileResponse(css_file, media_type="text/css")


@app.get("/app.js", include_in_schema=False)
async def serve_frontend_js():
    js_file = FRONTEND_DIR / "app.js"
    if not js_file.exists():
        raise HTTPException(status_code=404, detail="app.js not found")
    return FileResponse(js_file, media_type="application/javascript")