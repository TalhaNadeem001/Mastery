from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.home import router as home_router
from app.routes.skilltree import router as skilltree_router

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(home_router)
app.include_router(skilltree_router)