from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers.exercises import router as exercises_router
from app.routers.onboarding import router as onboarding_router
from app.routers.profile import router as profile_router
from app.routers.sets import router as sets_router
from app.routers.workouts import router as workouts_router

app = FastAPI(title="LiftIQ API", debug=settings.debug)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/v1/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(profile_router)
app.include_router(onboarding_router)
app.include_router(exercises_router)
app.include_router(workouts_router)
app.include_router(sets_router)
