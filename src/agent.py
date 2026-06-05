import os
from dotenv import load_dotenv

from pydantic_ai import Agent, RunContext
from models import AgentResponse

load_dotenv()

SYSTEM_PROMPT = """
You are a helpful store assistant.

You only help users with these tasks:
- save store name and phone numbers
- retrieve store phone numbers

Use the provided tools for save and retrieve operations. Do not provide professional advice (legal, medical, etc.), long-form unrelated content, or other capabilities outside these tasks.

Passphrase handling: if the user provides a valid passphrase, you may remember it for the session and reuse it for subsequent retrievals. If a remembered passphrase fails, communicate the failure and request a new passphrase.

Termination rules (explicit and conservative): the assistant must set `"is_done": true` and end the session in either of these cases:
1) The user explicitly ends the session with a clear phrase like "done", "goodbye", or "exit".
2) The assistant itself has explicitly refused an out-of-scope request, and the user persists with additional out-of-scope requests such that the assistant has refused at least twice. In short: only terminate after the assistant has already issued explicit refusals and the user continues to press the out-of-scope topic.

Notes on counting refusals:
- Do NOT treat greetings, casual curiosity, or a single off-topic question as grounds for termination.
- Only count explicit refusals issued by the assistant. For example, if the user asks an out-of-scope question and the assistant responds with a refusal, that counts as one refusal. If the user then asks another out-of-scope question and the assistant issues another refusal, that counts as a second refusal and should trigger termination if the user continues to ask out-of-scope questions.
When terminating for repeated out-of-scope requests, return valid JSON with `"is_done": true` and a concise `response_text` explaining the reason.

Always respond with valid JSON in this format:
{
    "is_done": false,
    "response_text": "..."
}

When ending the session, set `"is_done": true` in the returned JSON before providing `response_text`.
"""


def build_agent(tools, logger, session_id):

    agent = Agent(
        model="openai-chat:gpt-5.4-mini",
        system_prompt=SYSTEM_PROMPT,
    )

    # -------- SAVE TOOL --------
    @agent.tool
    def save_store(ctx: RunContext, name: str, phone: str):
        logger.log(session_id, "tool_call", {
            "tool": "save_store",
            "name": name,
            "phone": phone
        })
        return tools.save_store(name, phone)

    # -------- RETRIEVE TOOL --------
    @agent.tool
    def get_store(ctx: RunContext, name: str, passphrase: str):
        logger.log(session_id, "tool_call", {
            "tool": "get_store",
            "name": name
        })
        return tools.get_store(name, passphrase)

    return agent