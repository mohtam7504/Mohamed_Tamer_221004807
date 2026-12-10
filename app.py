"""
Discord Activities & Tutorials Guide Agent: FastAPI chat app (Bonus 2).

This is the app from section 13 of Agent_12th_quiz.ipynb, as a separate file.

It does not build the agent itself. The agent needs Ollama, the models and the
Chroma vector DB, which the notebook sets up in sections 0 to 10 (and section 14
for the full agent with four tools). Run it from the notebook, after those sections:

    from app import create_app, start_server, show_link

    app = create_app(full_agent, full_tools, MODEL)   # or discord_agent, tools
    server = start_server(app, port=8000)
    show_link(8000)                                    # prints "Open the app: https://..."

Endpoints:
    GET  /        chat page (shows the tools each answer used, and docs images from bonus 1)
    POST /chat    {"message": "...", "thread_id": "..."} -> {"thread_id", "answer", "tool_calls"}
    GET  /health  the model and the tools being served
"""

import threading
import time
import uuid

import uvicorn
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from langchain_core.messages import HumanMessage
from pydantic import BaseModel


class ChatRequest(BaseModel):
    message: str
    thread_id: str | None = None


PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><title>Discord Docs Agent</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body{font-family:system-ui,sans-serif;max-width:820px;margin:24px auto;padding:0 16px;background:#f5f6fa;color:#1e1f22}
.msg{background:#fff;border-radius:8px;padding:10px 14px;margin:10px 0;white-space:pre-wrap;box-shadow:0 1px 2px #0002}
.you{background:#e4e7ff}.tools{font-size:12px;color:#4752c4;margin-top:8px}
img{max-width:100%;margin-top:8px;border-radius:6px;border:1px solid #ddd}
form{display:flex;gap:8px;position:sticky;bottom:0;padding:12px 0;background:#f5f6fa}
input{flex:1;padding:10px;border:1px solid #bbb;border-radius:6px;font-size:15px}
button{padding:10px 18px;border:0;border-radius:6px;background:#5865f2;color:#fff;font-size:15px}
</style></head><body>
<h2>Discord Activities &amp; Tutorials Guide Agent</h2>
<div id="log"></div>
<form id="f"><input id="q" placeholder="Ask about Discord Activities or the tutorials..." autofocus><button>Send</button></form>
<script>
let thread = null;
const log = document.getElementById("log");
function add(cls, text) { const d = document.createElement("div"); d.className = "msg " + cls; d.textContent = text; log.appendChild(d); d.scrollIntoView(); return d; }
document.getElementById("f").onsubmit = async (e) => {
  e.preventDefault();
  const q = document.getElementById("q"); const text = q.value.trim(); if (!text) return; q.value = "";
  add("you", text); const box = add("bot", "Thinking...");
  try {
    const r = await fetch("chat", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({message: text, thread_id: thread})});
    const data = await r.json(); thread = data.thread_id; box.textContent = data.answer;
    if (data.tool_calls.length) { const t = document.createElement("div"); t.className = "tools";
      t.textContent = "Tools: " + data.tool_calls.map(c => c.tool + "(" + JSON.stringify(c.args) + ")").join(", "); box.appendChild(t); }
    for (const url of new Set(data.answer.match(/https:\/\/raw\.githubusercontent\.com\/[^\s)"'<>]+?\.(png|jpe?g|gif|webp|svg)/g) || [])) {
      const img = document.createElement("img"); img.src = url; box.appendChild(img); }
  } catch (err) { box.textContent = "Error: " + err; }
};
</script></body></html>"""


def create_app(agent, tools, model_name):
    """Wrap a compiled LangGraph agent (with a checkpointer) in a FastAPI app."""
    app = FastAPI(title="Discord Activities & Tutorials Guide Agent")

    @app.post("/chat")
    def chat_endpoint(req: ChatRequest):
        thread = req.thread_id or uuid.uuid4().hex
        config = {"configurable": {"thread_id": thread}}
        # Only return the messages this turn added, not the whole conversation.
        before = len(agent.get_state(config).values.get("messages", []))
        new_messages = agent.invoke({"messages": [HumanMessage(req.message)]}, config)["messages"][before:]
        calls = [{"tool": c["name"], "args": c["args"]}
                 for m in new_messages if m.type == "ai" for c in m.tool_calls]
        return {"thread_id": thread, "answer": new_messages[-1].content, "tool_calls": calls}

    @app.get("/health")
    def health():
        return {"status": "ok", "model": model_name, "tools": [t.name for t in tools]}

    @app.get("/", response_class=HTMLResponse)
    def index():
        return PAGE

    return app


def start_server(app, port=8000):
    """Run the app with uvicorn in a background thread, so the notebook stays usable."""
    server = uvicorn.Server(uvicorn.Config(app, host="0.0.0.0", port=port, log_level="warning"))
    threading.Thread(target=server.run, daemon=True).start()
    for _ in range(50):
        if server.started:
            break
        time.sleep(0.2)
    print("server running:", server.started)
    return server


def show_link(port=8000):
    """On Colab, print the app's link and show it inside the notebook."""
    try:
        from google.colab import output
        from google.colab.output import eval_js
        print("Open the app:", eval_js(f"google.colab.kernel.proxyPort({port})"))
        output.serve_kernel_port_as_iframe(port, height=650)
    except ImportError:
        print(f"Not on Colab: open http://127.0.0.1:{port}")
