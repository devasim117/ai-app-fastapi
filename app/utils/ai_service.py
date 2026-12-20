from app.services.ai_service import AIservice


def get_ai_service():
    return AIservice(model="phi")
