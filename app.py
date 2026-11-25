"""Chat UI for Ask-My-Docs, running on your own computer.

Drafted by the Antigravity agent on camera, then reviewed and fixed: one conversation per browser session.
    uv run app.py
"""
import gradio as gr

from assistant import ask


def respond(message, history, request: gr.Request):
    # Each browser session gets its own thread_id, so two windows (or two visitors) never share one conversation
    response = ask(message, request.session_hash)

    if not response["citations"]:
        return response["answer"]
    sources = ""
    for citation in response["citations"]:
        sources += f"\n- {citation['source']}, page {citation['page']}"
    return response["answer"] + "\n\nSources:" + sources


demo = gr.ChatInterface(respond, title="Kettlecrest Ask-My-Docs")
# Opens at http://127.0.0.1:7860. Add share=True for a temporary public link (some work laptops block it)
demo.launch()
