from fastapi import FastAPI
from app.routers import users, conversation, chat, utils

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



