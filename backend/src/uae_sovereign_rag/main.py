from uuid import uuid4

from fastapi import FastAPI, Request, Response

from uae_sovereign_rag.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name)

    @app.middleware("http")
    async def attach_request_id(request: Request, call_next) -> Response:
        request_id = request.headers.get("X-Request-ID") or str(uuid4())
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response

    @app.get("/health")
    async def health() -> dict:
        return {
            "status": "ok",
            "app": settings.app_name,
            "environment": settings.environment,
            "azure_region": settings.azure_region,
            "modes": {
                "auth": settings.auth_mode,
                "graph": settings.graph_mode,
                "ocr": settings.ocr_mode,
                "search": settings.search_mode,
                "llm": settings.llm_mode,
            },
        }

    return app


app = create_app()
