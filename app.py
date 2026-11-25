from typing import Any
import gradio as gr
from assistant import ask


def chat(
    message: str,
    _history: list[dict[str, Any]],
    request: gr.Request,
) -> str:
    """Send a user message to ask() using the browser session as thread_id."""
    thread_id: str = request.session_hash or "default"
    result: dict[str, Any] = ask(message, thread_id)
    answer: str = result["answer"]
    citations: list[dict[str, Any]] = result["citations"]
    if not citations:
        return answer
    sources: str = "\n".join(
        f"- {c['source']}, page {c['page']}" for c in citations
    )
    return f"{answer}\n\nSources:\n{sources}"


demo = gr.ChatInterface(chat)

if __name__ == "__main__":
    demo.launch()
