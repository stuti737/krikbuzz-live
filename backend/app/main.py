from backend.app.websockets.live import router as live_router
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.api.chat_ws import router as chat_ws_router
from backend.app.api.match_qa import router as match_qa_router
from backend.app.api.leaderboard import router as leaderboard_router
from backend.app.api.matches import router as matches_router
from backend.app.api.balls import router as balls_router
from backend.app.api.auth import router as auth_router
from backend.app.api.predictions import router as predictions_router
from backend.app.api.chat import router as chat_router

app = FastAPI(
    title="Krikbuzz Live API",
    description="Real-time cricket match centre with AI",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    aallow_origins=[
        "http://localhost:5173",
        "https://krikbuzz-live-six-lyart.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routes
app.include_router(matches_router)
app.include_router(balls_router)
app.include_router(live_router)
app.include_router(auth_router)
app.include_router(predictions_router)
app.include_router(leaderboard_router)
app.include_router(chat_ws_router)
app.include_router(match_qa_router)
app.include_router(chat_router)

@app.get("/api/health")
async def health_check():
    return {"status": "ok"}


@app.get("/")
async def root():
    return {"message": "Welcome to Krikbuzz Live!"}
