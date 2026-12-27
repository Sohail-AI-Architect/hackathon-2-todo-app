import os
from urllib.parse import urlsplit

from fastapi.middleware.cors import CORSMiddleware


def allowed_origins() -> list[str]:
    """Use exact browser origins. Explicit configuration replaces the defaults."""
    defaults = "https://hackathon-2-todo-app-six.vercel.app"
    if os.getenv("ENVIRONMENT", "development").lower() == "development":
        defaults += ",http://localhost:3000,http://127.0.0.1:3000"

    origins = []
    for item in os.getenv("CORS_ORIGINS", defaults).split(","):
        origin = item.strip().removesuffix("/")
        if not origin:
            continue
        url = urlsplit(origin)
        if (
            url.scheme not in {"http", "https"}
            or not url.hostname
            or url.username is not None
            or url.path or url.query or url.fragment
            or "*" in origin
            or any(char.isspace() for char in origin)
        ):
            raise ValueError("CORS_ORIGINS must contain exact HTTP(S) origins")
        origins.append(origin)
    return origins


def configure_cors(app) -> None:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins(),
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )
