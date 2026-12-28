from dataclasses import dataclass
from typing import Annotated

import httpx
from fastapi import Depends, HTTPException

from env.gateway import env as gateway_env
from utils.mistral import (
    caller_credentials,
    mistral_app_token,
    mistral_api_url,
    mistral_credential_configured,
)


@dataclass
class CallerContext:
    owner_id: str
    server_url: str
    token: str


async def get_caller_context() -> CallerContext:
    credentials = caller_credentials()
    if credentials is None:
        if gateway_env.apps_proxy_url:
            raise HTTPException(status_code=401, detail="Connexion Mistral requise.")
        if not mistral_credential_configured():
            return CallerContext(owner_id="local", server_url="", token="")
        return CallerContext(
            owner_id="local",
            server_url=mistral_api_url(),
            token=mistral_app_token(),
        )

    server_url = credentials.server_url
    token = credentials.token
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{server_url}/v1/users/me",
                headers={"Authorization": f"Bearer {token}"},
            )
            response.raise_for_status()
    except httpx.HTTPError as error:
        raise HTTPException(
            status_code=401, detail="Session Mistral invalide ou expirée."
        ) from error
    identity = response.json()
    return CallerContext(owner_id=identity["id"], server_url=server_url, token=token)


CallerContextDep = Annotated[CallerContext, Depends(get_caller_context)]
