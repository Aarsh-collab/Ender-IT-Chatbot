import os
from fastapi import Header, HTTPException, status
from typing import Optional

# Load admin key from environment
ADMIN_API_KEY = os.getenv("ADMIN_API_KEY")


def require_admin(x_admin_key: Optional[str] = Header(None)):
    if ADMIN_API_KEY is None:
        raise RuntimeError("ADMIN_API_KEY is not set in environment")

    if x_admin_key is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing admin API key",
        )

    if x_admin_key != ADMIN_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid admin API key",
        )

    return True