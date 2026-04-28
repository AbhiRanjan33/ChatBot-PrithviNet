"""
FastAPI router: /api/v1/chatbot
Accepts POST with either { "query": "..." } or { "question": "..." }
Returns { "response": "..." } as required by the spec.
Also handles OPTIONS preflight.
"""

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from app.utils.smart_fetch import smart_fetch
from app.services.llm_service import generate_reasoning
from app.utils.helpers import serialize_mongo
import json
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.options("/api/v1/chatbot")
async def chatbot_v1_options():
    """Handle CORS preflight."""
    return JSONResponse(
        content={},
        headers={
            "Access-Control-Allow-Origin":  "*",
            "Access-Control-Allow-Methods": "POST, OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type, Authorization",
        },
    )


@router.post("/api/v1/chatbot")
async def chatbot_v1(request: Request):
    """
    POST /api/v1/chatbot
    Body: { "query": "..." }  OR  { "question": "..." }
    Returns: { "response": "..." }
    """
    try:
        body = await request.json()
    except Exception:
        logger.error("[chatbot_v1] Failed to parse JSON body")
        return JSONResponse(
            status_code=400,
            content={"response": "Invalid JSON body"},
        )

    # Accept both field names for compatibility
    question = body.get("query") or body.get("question") or ""
    if not question.strip():
        return JSONResponse(
            status_code=400,
            content={"response": "Missing 'query' field in request body"},
        )

    logger.info(f"[chatbot_v1] Received question: {question[:80]!r}")

    try:
        raw_data     = smart_fetch(question)
        compact_data = serialize_mongo(raw_data)
        data_context = json.dumps(compact_data, indent=2)

        answer = generate_reasoning(
            question=question,
            data_context=data_context,
            industry_mapping={},
        )

        logger.info("[chatbot_v1] Answer generated successfully")
        return JSONResponse(
            content={
                "response": answer,
                "retrieved_data_summary": {
                    col: len(docs) for col, docs in raw_data.items()
                },
            }
        )

    except Exception as e:
        logger.error(f"[chatbot_v1] Error: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "response": (
                    "Sorry, I encountered an error processing your request. "
                    f"Details: {str(e)}"
                )
            },
        )
