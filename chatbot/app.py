from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import json
import os
from backend import chatbot, ingest_pdf, retrieve_all_threads

from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure static dir exists
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def read_root():
    with open("static/index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/upload_pdf")
async def upload_pdf_endpoint(
    file: UploadFile = File(...),
    thread_id: str = Form(...)
):
    try:
        contents = await file.read()
        summary = ingest_pdf(
            file_bytes=contents,
            thread_id=thread_id,
            filename=file.filename
        )
        return {"status": "success", "summary": summary}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/chat_stream")
async def chat_stream_endpoint(message: str, thread_id: str):
    CONFIG = {
        'configurable': {'thread_id': thread_id},
        'metadata': {'thread_id': thread_id},
        'run_name': 'chat_turn',
    }
    
    def generate():
        for message_chunk, metadata in chatbot.stream(
            {'messages': [HumanMessage(content=message)]},
            config=CONFIG,
            stream_mode='messages'
        ):
            if isinstance(message_chunk, ToolMessage):
                tool_name = getattr(message_chunk, 'name', 'tool')
                yield f"data: {json.dumps({'type': 'tool', 'name': tool_name})}\n\n"
            if isinstance(message_chunk, AIMessage) and message_chunk.content:
                yield f"data: {json.dumps({'type': 'message', 'content': message_chunk.content})}\n\n"
        yield f"data: {json.dumps({'type': 'end'})}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")

@app.get("/threads")
async def get_threads_endpoint():
    threads = retrieve_all_threads()
    return {"threads": threads}

@app.get("/history/{thread_id}")
async def get_history_endpoint(thread_id: str):
    state = chatbot.get_state(config={'configurable': {'thread_id': thread_id}})
    messages = state.values.get('messages', [])
    history = []
    for msg in messages:
        if isinstance(msg, HumanMessage):
            history.append({'role': 'user', 'content': msg.content})
        elif isinstance(msg, AIMessage) and msg.content:
            history.append({'role': 'ai', 'content': msg.content})
    return {"messages": history}
