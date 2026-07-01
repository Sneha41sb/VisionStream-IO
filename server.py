import asyncio
import random
from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel

app = FastAPI()

# --- HIERARCHICAL MEMORY MANAGEMENT LAYER ---
class HierarchicalMemory:
    """
    Implements a multi-tier memory structure to mimic context compression 
    and avoid unbounded token growth over continuous live feeds.
    """
    def __init__(self):
        self.short_term_buffer = []   # Holds incoming raw frame metadata tracking [cite: 358]
        self.mid_term_summaries = []  # Holds compiled text summaries of old blocks [cite: 359]
        self.long_term_archive = []   # Holds aggregated, long-horizon narrative history [cite: 360]
        
    def add_frame(self, timestamp, frame_idx):
        """Appends incoming frame tracking to rolling short-term memory."""
        self.short_term_buffer.append({"ts": timestamp, "idx": frame_idx})
        
        # When short-term hits 5 frames, compress to Mid-Term to emulate token savings [cite: 358, 359]
        if len(self.short_term_buffer) >= 5:
            self._consolidate_to_mid_term()

    def _consolidate_to_mid_term(self):
        """Simulates compiling an old visual frame block into a short text summary."""
        start_idx = self.short_term_buffer[0]["idx"]
        end_idx = self.short_term_buffer[-1]["idx"]
        
        summary = f"Frames {start_idx}-{end_idx}: Constant environment monitoring. No anomalies detected."
        self.mid_term_summaries.append(summary)
        print(f"📝 [Memory Tier 1] Compressed raw short-term data into text: '{summary}'")
        
        # Clear short-term buffer to simulate KV-cache optimization [cite: 370]
        self.short_term_buffer.clear()
        
        # When mid-term summaries hit 3 entries, archive to long-term memory [cite: 360]
        if len(self.mid_term_summaries) >= 3:
            self._consolidate_to_long_term()

    def _consolidate_to_long_term(self):
        """Aggregates multiple mid-term text fragments into an archive block[cite: 360]."""
        archive_block = " | ".join(self.mid_term_summaries)
        consolidated_archive = f"Archived History [Block {len(self.long_term_archive)+1}]: ({archive_block})"
        self.long_term_archive.append(consolidated_archive)
        
        print(f"🗄️ [Memory Tier 2] Aggressively compressed mid-term summaries into Long-Term Storage!")
        self.mid_term_summaries.clear()


# Stateful session registry keeping track of execution history and memory modules 
sessions_db = {
    "visionstream-cross-platform-session": {
        "delegation_pending": False,
        "background_result": None,
        "frame_count": 0,
        "memory": HierarchicalMemory()
    }
}

class StreamPayload(BaseModel):
    session_id: str
    timestamp: int
    frame_data: str
    user_query: str

async def mock_background_brain_task(session_id: str):
    """Simulates offloading a complex reasoning task to an asynchronous background worker."""
    print(f"⚙️ [Background Loop] Processing complex visual reasoning task asynchronously...")
    # Simulates a variable processing delay to mimic a large background model [cite: 232]
    await asyncio.sleep(5) 
    
    sessions_db[session_id]["background_result"] = "<html><body><h1>VisionStream HTML Result</h1></body></html>"
    sessions_db[session_id]["delegation_pending"] = False
    print(f"✅ [Background Loop] Task complete! Result cached for session {session_id}.")

@app.get("/")
async def root():
    return {"status": "VisionStream-IO Backend is running! Send POST requests to /stream"}

@app.post("/stream")
async def process_stream(payload: StreamPayload, background_tasks: BackgroundTasks):
    session = sessions_db.get(payload.session_id)
    if not session:
        return {"action": "</silence>", "message": "Session uninitialized."}
    
    session["frame_count"] += 1
    frame_idx = session["frame_count"]

    # Funnel incoming context metadata straight into our Hierarchical Memory System
    session["memory"].add_frame(payload.timestamp, frame_idx)

    # 1. Seam Check: Is an async background result ready to fold back into execution history? [cite: 96, 234]
    if session["background_result"] and not session["delegation_pending"]:
        result = session["background_result"]
        session["background_result"] = None  # Flush out cache
        return {
            "action": "</response>",
            "message": f"Background brain successfully finished the task! Code folded back: {result}"
        }

    # 2. Safe Guard: If a delegation is currently pending, hold presence but stay silent [cite: 235]
    if session["delegation_pending"]:
        return {"action": "</silence>", "message": "Background task is still executing. Holding presence..."}

    # 3. Core Interaction Engine (Emulating per-second VLM policy decisions) [cite: 48, 141]
    # We deliberately execute an autonomous handoff on the 10th streamed frame to demo the system [cite: 147]
    if frame_idx == 10:
        session["delegation_pending"] = True
        # Offload hard problem to background brain asynchronously without pausing the 1 Hz stream [cite: 96]
        background_tasks.add_task(mock_background_brain_task, payload.session_id)
        return {
            "action": "</delegate>",
            "message": "Visual context too complex. Handing off to background brain asynchronously..."
        }
    
    # Otherwise evaluate proactive response criteria [cite: 54]
    current_decision = random.choice(["</silence>", "</silence>", "</response>"])
    
    if current_decision == "</response>":
        return {"action": "</response>", "message": f"Proactive observation triggered at frame {frame_idx}!"}
    
    return {"action": "</silence>", "message": "Watching..."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)