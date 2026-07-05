"""
AI Test Automation Platform - Backend API (Simplified)
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pathlib import Path
from datetime import datetime
import uuid

app = FastAPI(title="AI Test Automation Platform")

# Get the directory paths
BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage
flows = {}
test_runs = {}


@app.get("/")
async def root():
    """Serve the frontend HTML"""
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/api/health")
async def health():
    return {"message": "AI Test Platform API", "version": "1.0.0", "status": "healthy"}


@app.post("/api/flows")
async def create_flow(request: Request):
    data = await request.json()
    flow_id = str(uuid.uuid4())
    flows[flow_id] = {
        "id": flow_id,
        "name": data.get("name"),
        "instructions": data.get("instructions"),
        "created_at": datetime.now().isoformat(),
        "status": "pending"
    }
    return JSONResponse(flows[flow_id])


@app.get("/api/flows")
async def list_flows():
    return {"flows": list(flows.values())}


@app.get("/api/flows/{flow_id}")
async def get_flow(flow_id: str):
    if flow_id not in flows:
        return JSONResponse({"error": "Flow not found"}, status_code=404)
    return JSONResponse(flows[flow_id])


@app.post("/api/flows/{flow_id}/run")
async def run_flow(flow_id: str):
    if flow_id not in flows:
        return JSONResponse({"error": "Flow not found"}, status_code=404)

    run_id = str(uuid.uuid4())
    test_runs[run_id] = {
        "id": run_id,
        "flow_id": flow_id,
        "status": "passed",
        "started_at": datetime.now().isoformat(),
        "duration": "2.5s"
    }

    return JSONResponse(test_runs[run_id])


@app.get("/api/runs")
async def list_runs():
    return {"runs": list(test_runs.values())}


if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 AI Test Automation Platform")
    print("="*60)
    print("\n✅ Server starting...")
    print(f"📂 Serving from: {FRONTEND_DIR}")
    print(f"\n🌐 Open your browser and go to:")
    print(f"   👉 http://localhost:8000")
    print(f"\n📝 API Documentation:")
    print(f"   http://localhost:8000/docs")
    print("\n" + "="*60 + "\n")

    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
