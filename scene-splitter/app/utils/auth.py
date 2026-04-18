import json
import os
import time
import urllib.request
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import jwt
from jose.exceptions import JWTError

AUTH_ENABLED = os.getenv("AUTH_ENABLED", "false").lower() == "true"
KEYCLOAK_URL = os.getenv("KEYCLOAK_URL", "http://keycloak:8080").rstrip("/")
KEYCLOAK_REALM = os.getenv("KEYCLOAK_REALM", "story-illustrator")
KEYCLOAK_CLIENT_ID = os.getenv("KEYCLOAK_CLIENT_ID", "story-illustrator-frontend")
KEYCLOAK_AUDIENCE = os.getenv("KEYCLOAK_AUDIENCE", "").strip()
KEYCLOAK_ISSUER = os.getenv("KEYCLOAK_ISSUER", "").strip()
JWKS_TTL_SECONDS = int(os.getenv("KEYCLOAK_JWKS_TTL", "300"))

ISSUER = KEYCLOAK_ISSUER or f"{KEYCLOAK_URL}/realms/{KEYCLOAK_REALM}"
JWKS_URL = f"{KEYCLOAK_URL}/realms/{KEYCLOAK_REALM}/protocol/openid-connect/certs"

_jwks_cache = {"keys": None, "expires_at": 0.0}
bearer = HTTPBearer(auto_error=False)


def _fetch_jwks() -> list:
    with urllib.request.urlopen(JWKS_URL, timeout=5) as response:
        if response.status != 200:
            raise RuntimeError(f"JWKS fetch failed: {response.status}")
        data = response.read()
    payload = json.loads(data.decode("utf-8"))
    return payload.get("keys", [])


def _get_jwks() -> list:
    now = time.time()
    if _jwks_cache["keys"] and now < _jwks_cache["expires_at"]:
        return _jwks_cache["keys"]
    keys = _fetch_jwks()
    _jwks_cache["keys"] = keys
    _jwks_cache["expires_at"] = now + JWKS_TTL_SECONDS
    return keys


def _get_key_for_kid(kid: str) -> Optional[dict]:
    for key in _get_jwks():
        if key.get("kid") == kid:
            return key
    return None


def _decode_token(token: str) -> dict:
    try:
        header = jwt.get_unverified_header(token)
    except JWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc

    key = _get_key_for_kid(header.get("kid"))
    if not key:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    options = {"verify_aud": bool(KEYCLOAK_AUDIENCE)}
    try:
        payload = jwt.decode(
            token,
            key,
            algorithms=[header.get("alg", "RS256")],
            issuer=ISSUER,
            audience=KEYCLOAK_AUDIENCE or None,
            options=options,
        )
    except JWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc

    if KEYCLOAK_CLIENT_ID and payload.get("azp") != KEYCLOAK_CLIENT_ID:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    return payload


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer)) -> dict:
    if not AUTH_ENABLED:
        return {"sub": "anonymous"}

    if not credentials or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing token")

    try:
        return _decode_token(credentials.credentials)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Auth service unavailable",
        ) from exc
