class AIservice:
    def __init__(self, model: str = "phi"):
        self.model = model

    async def generate(self, prompt: str):
        return {
            "model": self.model,
            "response": f"Response for: {prompt}"
        }