from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.todos import router as todo_router
from routes.auth import router as auth_router
from database.db import init_db

app = FastAPI(title="Todo API", version="2.0.0")

# Allow React to talk to FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create tables on startup
@app.on_event("startup")
def startup():
    init_db()

@app.get("/")
def root():
    return {"message": "Todo API is running! 🚀"}

app.include_router(auth_router)
app.include_router(todo_router)
