import os
import uvicorn
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

from backend.agent import HotelAgent
from scrapers.engine import ScraperEngine

app = FastAPI(title="Hotel Explorer Agent")

# Mount frontend
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
app.mount("/static", StaticFiles(directory=frontend_path), name="static")

agent = HotelAgent()
engine = ScraperEngine()

class ChatRequest(BaseModel):
    message: str

@app.get("/", response_class=HTMLResponse)
async def serve_index():
    with open(os.path.join(frontend_path, "index.html"), "r") as f:
        return f.read()

@app.post("/api/chat")
async def chat_endpoint(req: ChatRequest):
    response_text, should_search = await agent.process_message(req.message)
    return {
        "response": response_text,
        "should_search": should_search
    }

@app.get("/api/search")
async def search_endpoint(sort_by: str = "rating"):
    # Perform search using the current filters
    results = await engine.search_all(agent.current_filters)
    # Sort results
    sorted_results = engine.sort_results(results, by=sort_by)
    return [r.model_dump() for r in sorted_results]

@app.get("/api/filters")
async def get_filters():
    return agent.current_filters.model_dump()

if __name__ == "__main__":
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
