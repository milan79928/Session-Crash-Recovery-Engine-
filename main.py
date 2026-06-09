from fastapi import FastAPI
import uuid
import copy

app = FastAPI()

sessions = {}
checkpoints = {}
def save_checkpoint(session):

    session_id = session["session_id"]

    if session_id not in checkpoints:
        checkpoints[session_id] = []

    version = len(checkpoints[session_id]) + 1

    checkpoint = {
        "version": version,
        "data": copy.deepcopy(session)
    }

    checkpoints[session_id].append(checkpoint)

def validate_checkpoint(checkpoint):

    data = checkpoint["data"]

    if data["current_question"] is None:
        return False

    if not isinstance(data["answers"], list):
        return False

    return True
@app.get("/")

def home():
    return {"message": "Project Running Successfully"}

@app.post("/start-session")

def start_session():

    session_id = str(uuid.uuid4())

    session = {
        "session_id": session_id,
        "current_question": 1,
        "answers": [],
        "status": "ACTIVE"
    }

    sessions[session_id] = session

    return session

@app.post("/submit-answer")

def submit_answer(session_id: str, answer: str):

    if session_id not in sessions:
        return {"error": "Session not found"}

    sessions[session_id]["answers"].append(answer)
    sessions[session_id]["current_question"] += 1
    save_checkpoint(sessions[session_id])
    return sessions[session_id]

@app.get("/resume/{session_id}")
def resume_session(session_id: str):

    if session_id not in checkpoints:
        return {"error": "No checkpoint found"}

    all_checkpoints = checkpoints[session_id]

    for cp in reversed(all_checkpoints):

        if validate_checkpoint(cp):
            return cp["data"]

    return {"error": "No valid checkpoint found"}

@app.get("/checkpoints/{session_id}")
def view_checkpoints(session_id: str):

    if session_id not in checkpoints:
        return {"error": "No checkpoints found"}

    return checkpoints[session_id]
@app.post("/simulate-crash/{session_id}")
def simulate_crash(session_id: str):

    if session_id not in sessions:
        return {"error": "Session not found"}

    del sessions[session_id]

    return {"message": "Session crashed successfully"}