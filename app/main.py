# from contextlib import asynccontextmanager

from fastapi import FastAPI
# from app.utils.db import Base, engine
import app.models
from app.routers import users, conversation, chat, utils

# Ran from terminal to register create DB table
# python -c "from app.utils.db import Base, engine; from app.models.user import User; Base.metadata.create_all(bind=engine); print(Base.metadata.tables.keys())"

# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     Base.metadata.create_all(bind=engine)
#     yield
    

app = FastAPI(
    title="AI backend api",
    description="Learning fast api for ai",
    version="1.0.0"
)

secret = "my_secret"


app.include_router(users.router)
app.include_router(conversation.router)
app.include_router(chat.router)
app.include_router(utils.router)
@app.get("/")
def home():
    return {"message":"Welcome to ai api","status":"running"}



