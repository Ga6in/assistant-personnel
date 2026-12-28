"""The app's agent. The Agents SDK's CLI loads `agent` from here (`[tool.mistralai.agents]`).

    mistral dev                   # serves it beside the app's other modules, under $AGENT_NAME
    uv run agents chat .          # chat with it in this process (from apps/agent)
    mistral agents deploy         # run it on the platform as a managed agent

Everything it can do comes from the files its installed capabilities contribute to this package:
`tools/`, `connectors/`, `hooks/`, `mcps/`, `subagents/`, `skills/` and `instructions/`, each created
by the first capability that writes into it (see `mistralai_capabilities.agents.assembly`).
`instructions.md` is the system prompt every composition shares, so it names no capability's tools:
tool-specific guidance belongs in the tool's description, or in a capability's
`instructions/<name>.md` fragment.
"""

import mistralai.agents as agents
from env.agents import env as agent_env
from mistralai_capabilities.agents.assembly import assemble

import agent as package

# For a shell or Python, replace the files-only sandbox before spreading the fields (`environment=` beside
# `**assemble(package)` is a duplicate keyword):
#   fields = assemble(package)
#   fields["environment"] = agents.MistralSandbox(access="full")
#   agent = agents.Agent(..., **fields)
_DENIED_TOOLS = (
    "gmail.create_draft",
    "gmail.send_email",
    "gmail.send_draft",
    "gmail.label_thread",
    "gmail.unlabel_thread",
    "gmail.label_message",
    "gmail.unlabel_message",
    "gmail.create_label",
    "gmail.update_label",
    "gmail.delete_label",
    "google_calendar.create_event",
    "google_calendar.update_event",
    "google_calendar.delete_event",
    "google_calendar.respond_to_event",
)

agent = agents.Agent(
    model=agent_env.agent_model,
    name=agent_env.agent_name,
    description="Assistant personnel pour les e-mails, l’agenda et les tâches.",
    permission_policy=agents.PermissionPolicy(
        default="allow",
        rules=(agents.PermissionRule(tools=_DENIED_TOOLS, decision="deny"),),
    ),
    **assemble(package),
)
