from fastapi import APIRouter
from fastapi.responses import JSONResponse
from app.models.request_models import ChatRequest
from app.utils.smart_fetch import smart_fetch
from app.services.llm_service import generate_reasoning
from app.utils.helpers import serialize_mongo
import json

router = APIRouter()


@router.post("/chat")
def chat(request: ChatRequest):
    try:
        # 1. Smart-fetch relevant data from MongoDB (no LLM call needed)
        raw_data = smart_fetch(request.question)

        # 2. Serialize for LLM context
        compact_data = serialize_mongo(raw_data)
        data_context = json.dumps(compact_data, indent=2)

        # 3. Single Gemini call to generate the final answer
        answer = generate_reasoning(
            question=request.question,
            data_context=data_context,
            industry_mapping={}
        )

        return {
            "answer": answer,
            "retrieved_data_summary": {
                col: len(docs) for col, docs in raw_data.items()
            }
        }

    except Exception as e:
        print(f"[chat] Error: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "answer": (
                    "Sorry, I encountered an error processing your request. "
                    f"Details: {str(e)}"
                ),
                "retrieved_data_summary": {}
            }
        )