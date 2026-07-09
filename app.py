import asyncio
import subprocess
import sys
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from fastapi import FastAPI, Request, UploadFile, File
from fastapi.responses import HTMLResponse, JSONResponse
from agentspan.agents import Agent, AgentRuntime

# Agent prompt
INSTRUCTIONS = """You are an expert React UI component builder. You receive \
screenshots of UI designs and recreate them as clean, production-ready \
React + TypeScript components.

Rules:
- Match the screenshot's layout, spacing, colors, and typography \
as closely as possible
- Use functional components with TypeScript
- Use Tailwind CSS for styling (utility classes only, no external CSS)
- Include proper TypeScript prop types via an interface
- Export the component as a named export
- Keep components focused and single-responsibility
- Include sensible defaults for optional props
- Use semantic HTML elements
- Add aria attributes for accessibility where appropriate

Return ONLY the complete component code, nothing else. \
Do not wrap in markdown code blocks."""

# Define the agent
agent = Agent(
    name="component_forge",
    model="openai/gpt-5.5",
    instructions=INSTRUCTIONS,
    max_turns=1,
)

# Directories
SCREENSHOT_DIR = Path(__file__).parent / "uploads"
SCREENSHOT_DIR.mkdir(exist_ok=True)
PREVIEW_DIR = Path(__file__).parent / "preview"


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Start the Vite dev server alongside FastAPI and stop it on shutdown."""
    vite = subprocess.Popen(
        ["npm", "run", "dev"],
        cwd=PREVIEW_DIR,
        stdout=sys.stdout,
        stderr=sys.stderr,
    )
    print("Started Vite dev server (preview)")
    await asyncio.sleep(2)
    yield
    vite.terminate()
    vite.wait()
    print("Stopped Vite dev server")


app = FastAPI(lifespan=lifespan)


@app.get("/", response_class=HTMLResponse)
async def index():
    return (Path(__file__).parent / "index.html").read_text()


@app.post("/generate")
async def generate(file: UploadFile = File(...)):
    try:
        dest = SCREENSHOT_DIR / "screenshot.png"
        dest.write_bytes(await file.read())

        with AgentRuntime() as runtime:
            result = runtime.run(
                agent,
                "Recreate this UI component as a React + TypeScript "
                "component with Tailwind CSS. Match the layout, spacing, "
                "colors, and typography as closely as possible.",
                media=[str(dest)],
            )

        output = result.output
        if isinstance(output, dict):
            output = output.get("result", str(output))
        output = str(output).strip()

        # Strip markdown code fences if the model wraps them
        if output.startswith("```tsx"):
            output = output[len("```tsx"):].strip()
        elif output.startswith("```typescript"):
            output = output[len("```typescript"):].strip()
        elif output.startswith("```"):
            output = output[3:].strip()
        if output.endswith("```"):
            output = output[:-3].strip()

        return {"code": output, "status": result.status}
    except Exception as e:
        print(f"Error: {e}")
        return {"code": f"Error: {e}", "status": "FAILED"}


@app.post("/api/preview")
async def proxy_preview(request: Request):
    """Proxy preview requests to the Vite dev server (avoids CORS issues)."""
    body = await request.body()
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "http://localhost:5173/api/preview",
                content=body,
                headers={"Content-Type": "application/json"},
            )
        return JSONResponse(resp.json(), status_code=resp.status_code)
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=502)


if __name__ == "__main__":
    import uvicorn

    print("App running on http://localhost:8123")
    print("Agentspan UI at http://localhost:6767")
    uvicorn.run(app, host="0.0.0.0", port=8123)
