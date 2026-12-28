from fastapi import FastAPI

from api.routers.api.v1.assistant import shutdown_sessions

order = 0


async def shutdown(app: FastAPI) -> None:
    await shutdown_sessions()
