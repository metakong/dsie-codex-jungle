import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from core.config import settings
from routers import health, demo, intake


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    if not settings.jungle_secret_key:
        print("[WARN] JUNGLE_SECRET_KEY is not set — all requests pass auth unauthenticated")
    if not settings.gemini_api_key and not settings.groq_api_key:
        print("[WARN] Neither GEMINI_API_KEY nor GROQ_API_KEY is set — LLM calls will fail")
    elif settings.gemini_api_key:
        print("[INFO] LLM provider: Google Gemini 2.5 Flash (primary)")
    else:
        print("[INFO] LLM provider: Groq Llama (GEMINI_API_KEY not set, using fallback)")
    print(f"[INFO] Jungle API online at http://127.0.0.1:{settings.port}")
    yield
    # Shutdown
    print("[INFO] Jungle API shutting down")


app = FastAPI(
    title="DSIE Codex Jungle API",
    description="The AI engine backend for The DSIE Codex LLC.",
    version="0.1.0",
    docs_url="/docs",
    redoc_url=None,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "x-jungle-secret", "x-forwarded-for"],
)

app.include_router(health.router)
app.include_router(demo.router)
app.include_router(intake.router)


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=settings.port,
        reload=True,
        log_level="info",
    )
