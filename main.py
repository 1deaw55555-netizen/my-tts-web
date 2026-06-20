import tempfile
import edge_tts
import os
from fastapi import FastAPI, Form
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.background import BackgroundTasks

app = FastAPI()

def cleanup_file(path: str):
    if os.path.exists(path):
        os.remove(path)

@app.get("/")
async def read_root():
    with open("index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(f.read())

@app.post("/generate")
async def generate_audio(background_tasks: BackgroundTasks, text: str = Form(...), voice: str = Form(...)):
    fd, path = tempfile.mkstemp(suffix=".mp3")
    os.close(fd)

    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(path)

    background_tasks.add_task(cleanup_file, path)

    return FileResponse(path, media_type="audio/mpeg", filename="audio.mp3")
