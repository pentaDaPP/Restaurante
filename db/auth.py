import hmac
import os
from fastapi import Header, HTTPException


def verificar_api_key(
    x_api_key: str | None = Header(default=None)
) -> str:
    api_key_correcta = os.getenv("ADMIN_API_KEY")

    if not api_key_correcta:
        raise HTTPException(
            status_code=500,
            detail="API Key del servidor no configurada"
        )

    if not x_api_key or not hmac.compare_digest(
        x_api_key.encode("utf-8"),
        api_key_correcta.encode("utf-8"),
    ):
        raise HTTPException(
            status_code=401,
            detail="API Key incorrecta"
        )

    return x_api_key
