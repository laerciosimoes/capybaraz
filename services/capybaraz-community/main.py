import json
import os
from contextlib import asynccontextmanager

import firebase_admin
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from firebase_admin import credentials

from presentation.routers import health
from presentation.routers.AdminReportsRouter import router as admin_reports_router
from presentation.routers.AdminRouter import router as admin_router
from presentation.routers.AnnouncementRouter import router as announcement_router
from presentation.routers.FeedRouter import router as feed_router
from presentation.routers.LeadRouter import router as lead_router
from presentation.routers.LGPDRouter import router as lgpd_router
from presentation.routers.PostRouter import router as post_router
from presentation.routers.ProfessionalRouter import router as professional_router
from presentation.routers.ProfileRouter import router as profile_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    key = json.loads(os.getenv("FIREBASE_SERVICE_ACCOUNT_KEY", "{}"))
    if key.get("type") == "service_account":
        cred = credentials.Certificate(key)
        firebase_admin.initialize_app(cred)
    yield
    if firebase_admin._apps:
        firebase_admin.delete_app(firebase_admin.get_app())


app = FastAPI(
    title="Capybaraz Community",
    description="Rede Social de Saúde — capybaraz-community service",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(profile_router)
app.include_router(lgpd_router)
app.include_router(feed_router)
app.include_router(post_router)
app.include_router(professional_router)
app.include_router(admin_router)
app.include_router(admin_reports_router)
app.include_router(lead_router)
app.include_router(announcement_router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8011, reload=True)
