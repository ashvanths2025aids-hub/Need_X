from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import Base, engine
from app.api import auth, profile, needs, assets, matching, demand, offers, bookings, payments, handover, return_api, condition, ratings

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="NeedX API",
    description="AI-powered access platform - Don't search for a product. Tell us what you need.",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(needs.router)
app.include_router(assets.router)
app.include_router(matching.router)
app.include_router(demand.router)
app.include_router(offers.router)
app.include_router(bookings.router)
app.include_router(payments.router)
app.include_router(handover.router)
app.include_router(return_api.router)
app.include_router(condition.router)
app.include_router(ratings.router)


@app.get("/")
async def root():
    return {
        "message": "Welcome to NeedX API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
