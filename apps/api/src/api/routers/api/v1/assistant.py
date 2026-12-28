from fastapi import APIRouter
from pydantic import BaseModel, Field
from mistralai import agents

from agent.main import agent
from agent.tools.tasks import TaskOwner
from api.deps import CallerContextDep

router = APIRouter(tags=["assistant"])
_sessions: dict[str, agents.Session] = {}


class AssistantRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


class AssistantResponse(BaseModel):
    response: str


def refuse_sign_ins(sign_in: agents.OpenSignIn) -> agents.SignInAnswer:
    return agents.SignInAnswer(denied=[request.id for request in sign_in.requests])


async def get_session(owner_id: str) -> agents.Session:
    session = _sessions.get(owner_id)
    if session is not None:
        return session
    if len(_sessions) >= 32:
        oldest_id = next(iter(_sessions))
        await _sessions.pop(oldest_id).cancel()
    session = await agent.start_session(
        session_inputs={TaskOwner.input_id: TaskOwner(owner_id=owner_id)},
        on_sign_in=refuse_sign_ins,
    )
    _sessions[owner_id] = session
    return session


async def shutdown_sessions() -> None:
    sessions = list(_sessions.values())
    _sessions.clear()
    for session in sessions:
        await session.cancel()


@router.post("", operation_id="chat_with_assistant", response_model=AssistantResponse)
async def chat_with_assistant(
    payload: AssistantRequest,
    context: CallerContextDep,
) -> AssistantResponse:
    """Ask the personal assistant a question."""
    session = await get_session(context.owner_id)
    state = await session.run(payload.message)
    if isinstance(state, agents.Completed):
        return AssistantResponse(
            response=state.text or "Je n’ai pas pu générer de réponse. Réessayez."
        )
    if isinstance(state, agents.Blocked):
        return AssistantResponse(
            response="Une action nécessite votre confirmation. Vous pouvez modifier vos données directement dans les cadres de l’app."
        )
    return AssistantResponse(
        response="L’assistant est momentanément indisponible. Réessayez dans un instant."
    )
