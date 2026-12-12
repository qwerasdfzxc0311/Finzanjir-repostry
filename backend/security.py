"""Minimal signed demo tokens. Replace with bank IdP/OIDC integration before production."""
import base64, hashlib, hmac, json, os, time
from fastapi import Header, HTTPException, Depends
SECRET = os.getenv("FINZANJIR_TOKEN_SECRET", "local-development-only-change-before-deploy").encode()
DEMO_MODE = os.getenv("FINZANJIR_DEMO_MODE", "true").lower() == "true"
def _b64(data: bytes) -> str: return base64.urlsafe_b64encode(data).decode().rstrip("=")
def issue_demo_token(role: str = "analyst") -> str:
    if not DEMO_MODE: raise HTTPException(404, "Demo rejimi o‘chirilgan")
    if role not in {"analyst", "reviewer", "admin"}: raise HTTPException(400, "Noto‘g‘ri demo roli")
    payload = {"sub": f"demo-{role}", "tenant": "demo-bank", "role": role, "exp": int(time.time()) + 3600, "demo": True}
    body = _b64(json.dumps(payload, separators=(",", ":")).encode())
    return body + "." + _b64(hmac.new(SECRET, body.encode(), hashlib.sha256).digest())
def verify_token(token: str) -> dict:
    try:
        body, signature = token.split(".", 1)
        expected = _b64(hmac.new(SECRET, body.encode(), hashlib.sha256).digest())
        if not hmac.compare_digest(signature, expected): raise ValueError("signature")
        payload = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
        if payload.get("exp", 0) < time.time(): raise ValueError("expired")
        return payload
    except Exception: raise HTTPException(401, "Token yaroqsiz yoki muddati tugagan")
def current_actor(authorization: str | None = Header(default=None)) -> dict:
    if not authorization or not authorization.startswith("Bearer "): raise HTTPException(401, "Bearer token talab qilinadi")
    return verify_token(authorization[7:])
def require_roles(*roles):
    def dependency(actor=Depends(current_actor)):
        if actor.get("role") not in roles: raise HTTPException(403, "Bu amal uchun vakolat yetarli emas")
        return actor
    return dependency
