import json
import uuid

from db import StoreDB
from tools import Tools
from tracing import EventLogger
from agent import build_agent
from summary_generator import generate_session_summary


def format_session_history(events):
    lines = []
    for event_type, payload in events:
        if event_type == "user_input":
            lines.append(f"User: {payload.get('text', '')}")
        elif event_type == "agent_output":
            response_text = payload.get("response_text") or payload.get("text") or str(payload)
            lines.append(f"Assistant: {response_text}")
        else:
            lines.append(f"{event_type}: {json.dumps(payload)}")
    return "\n".join(lines)


def main():
    db = StoreDB()
    logger = EventLogger(db, level="debug")
    tools = Tools(db)

    session_id = str(uuid.uuid4())

    agent = build_agent(tools, logger, session_id)

    print("\nStore Assistant started. Type 'done' to exit.\n")

    while True:
        user_input = input("> ")

        logger.log(session_id, "user_input", {
            "text": user_input
        })

        history_events = logger.get_session_events(session_id)
        recent_events = history_events[-5:]
        history_text = format_session_history(recent_events)

        prompt_text = (
            "Here is the session history so far:\n\n"
            f"{history_text}\n\n"
            "Please continue the conversation based on the latest user message."
        ) if history_text else user_input

        result = agent.run_sync(prompt_text)
        output = result.output

        logger.debug(session_id, "prompt_text", {
            "prompt_text": prompt_text
        })
        logger.debug(session_id, "raw_model_output", {
            "result_type": type(result).__name__,
            "output_type": type(output).__name__,
            "raw_output": repr(output)
        })

        # -----------------------------
        # Normalize output safely
        # -----------------------------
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
            normalized_output = {"text": str(output)}

        logger.debug(session_id, "normalized_output", normalized_output)

        text = normalized_output.get("response_text", normalized_output.get("text", str(output)))

        # -----------------------------
        # Trace clean structured output
        # -----------------------------
        logger.log(session_id, "agent_output", normalized_output)

        print("\n" + text + "\n")
        logger.debug(session_id, "response_text", {
            "response_text": text,
            "is_done": normalized_output.get("is_done", False)
        })

        # -----------------------------
        # LLM-controlled termination
        # -----------------------------
        is_done = bool(normalized_output.get("is_done", False))

        if is_done:
            logger.log(session_id, "session_end", {})

            history_events = logger.get_session_events(session_id)
            summary = generate_session_summary(history_events)
            db.save_session_summary(session_id, summary)
            logger.info(session_id, "session_summary", {"summary": summary})

            print("Agent ended session.\n")
            print("LLM-generated session summary saved.\n")
            break


if __name__ == "__main__":
    main()