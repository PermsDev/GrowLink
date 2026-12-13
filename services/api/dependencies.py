import os
import secrets

from fastapi import HTTPException, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer


security = HTTPBearer()


async def verify_internal_api_token(
    credentials: HTTPAuthorizationCredentials = Security(security),
):
    expected_token = os.getenv("INTERNAL_API_TOKEN", "").strip()

    if not expected_token:
        raise HTTPException(
            status_code=500,
            detail="Internal API token is not configured.",
        )

    if not secrets.compare_digest(
        credentials.credentials,
        expected_token,
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid API token.",
        )