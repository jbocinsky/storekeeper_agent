import json

from pydantic_ai import Agent

SUMMARY_SYSTEM_PROMPT = """
You are a conversation summarization assistant.

Given the conversation history below between a user and a store assistant, produce a concise summary of the interaction.
Focus on the user's intent, the actions taken, and any retrievals or saves.

Return valid JSON in this format:
{
  "response_text": "..."
}

Do not include the full conversation; only provide a concise session summary.
"""


def generate_session_summary(events):
    history_text = "\n".join(
        f"User: {payload.get('text', '')}" if event_type == "user_input"
        else f"Assistant: {payload.get('response_text') or payload.get('text') or str(payload)}"
        if event_type == "agent_output"
        else f"{event_type}: {json.dumps(payload)}"
        for event_type, payload in events
    )

    if not history_text:
        return "No conversation history was recorded."

    summary_agent = Agent(model="openai-chat:gpt-4o-mini", system_prompt=SUMMARY_SYSTEM_PROMPT)
    summary_prompt = (
        "Summarize the following conversation briefly and clearly. "
        "Return the summary in the required JSON format.\n\n"
        f"{history_text}"
    )

    result = summary_agent.run_sync(summary_prompt)
    output = result.output

    normalized_output = None
    if isinstance(output, str):
        try:
            normalized_output = json.loads(output)
        except json.JSONDecodeError:
            normalized_output = None

    if normalized_output is None and hasattr(output, "model_dump"):
        normalized_output = output.model_dump()

    if normalized_output is None and isinstance(output, dict):
        normalized_output = output

    if normalized_output is None:
        return "Summary generation failed."

    return normalized_output.get("response_text", "Summary unavailable.")
