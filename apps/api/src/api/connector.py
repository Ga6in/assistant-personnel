import json
from typing import Any

import httpx
from fastapi import HTTPException

from api.deps import CallerContext


async def call_connector(
    context: CallerContext,
    *,
    connector: str,
    tool: str,
    arguments: dict[str, Any],
) -> dict[str, Any]:
    if not context.server_url or not context.token:
        raise HTTPException(status_code=503, detail="Le service Mistral n’est pas configuré.")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{context.server_url}/v1/connectors/{connector}/tools/{tool}/call",
                headers={"Authorization": f"Bearer {context.token}"},
                json={"arguments": arguments},
            )
            response.raise_for_status()
    except httpx.HTTPError as error:
        raise HTTPException(
            status_code=502,
            detail=f"Le connecteur {connector} est indisponible. Vérifiez sa connexion.",
        ) from error

    data = response.json()
    for block in data.get("content") or []:
        text = block.get("text") if isinstance(block, dict) else None
        if not text:
            continue
        try:
            content = json.loads(text)
        except json.JSONDecodeError:
            continue
        if isinstance(content, dict):
            return content
    return {}
