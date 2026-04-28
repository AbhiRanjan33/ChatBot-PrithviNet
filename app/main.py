from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from mangum import Mangum
from app.api.chat import router as chat_router
from app.api.chatbot_v1 import router as chatbot_v1_router

app = FastAPI(
    title="Industrial Compliance Copilot",
    version="1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Legacy route: POST /chat  (used by old frontend)
app.include_router(chat_router)

# New standard route: POST /api/v1/chatbot
app.include_router(chatbot_v1_router)


@app.get("/")
def root():
    return {
        "message": "Industrial Compliance Copilot running",
        "endpoints": {
            "legacy":  "POST /chat       — { question }",
            "v1":      "POST /api/v1/chatbot — { query }",
        }
    }


# Vercel serverless handler (wraps FastAPI via ASGI)
handler = Mangum(app)