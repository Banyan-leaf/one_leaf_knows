from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from system.presentation.routes import entity, health, admin
import os

app = FastAPI(title="One Leaf Knows", version="2.0")

app.include_router(entity.router)
app.include_router(health.router)
app.include_router(admin.router)

static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")