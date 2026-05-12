from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware

from backend.graph.workflow import app_graph
from backend.services.react_runner import run_react_app
from backend.services.file_saver import save_project

import time
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1):\d+|https://.*\.vercel\.app",
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PromptRequest(BaseModel):
    prompt: str


# FINAL GENERATION ROUTE
@app.post("/generate")
def generate(request: PromptRequest):

    try:

        result = app_graph.invoke({
            "prompt": request.prompt,
            "fix_attempts": 0
        })

        if result.get("error"):

            raise RuntimeError(
                f"Generated project failed validation: {result['error']}"
            )

        project_data = result["result"]

        # SAVE PROJECT ONLY
        project_path = save_project(
            project_data
        )

        preview_url = ""

        if os.getenv("ENABLE_PREVIEW_SERVER", "false").lower() == "true":

            # Optional local-only preview. Browser Sandpack is the default runtime.
            preview_url = run_react_app(
                project_path
            )

        return {
            "project": project_data,
            "path": project_path,
            "preview_url": preview_url
        }

    except Exception as e:

        return JSONResponse(
            status_code=500,
            content={
                "error": str(e)
            }
        )


# PROGRESS STREAMING
def progress_generator(prompt: str):

    steps = [
        "Understanding request...",
        "Planning application structure...",
        "Generating React components...",
        "Creating styles...",
        "Validating project...",
        "Finalizing application..."
    ]

    for step in steps:

        yield f"data: {step}\n\n"

        time.sleep(1)

    yield f"data: PROJECT_READY\n\n"


# PROGRESS ROUTE
@app.post("/progress")
def progress(request: PromptRequest):

    return StreamingResponse(
        progress_generator(request.prompt),
        media_type="text/event-stream"
    )
