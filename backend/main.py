import json, logging, uuid
from fastapi import FastAPI, Depends, HTTPException, UploadFile, Response, Cookie
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from config import ROOT, UPLOADS, MAX_BYTES
from database import query
import auth, pdf_processor, vector_store, rag

app = FastAPI(title="AI PDF Chatbot")
User = Depends(auth.current_user)

class Login(BaseModel):
    username: str = Field(max_length=40)
    password: str = Field(max_length=72)

class Question(BaseModel):
    question: str = Field(min_length=1, max_length=2000)

def own_doc(doc_id, uid):
    if not query("SELECT 1 FROM docs WHERE id=? AND user_id=?", (doc_id, uid)):
        raise HTTPException(404, "Document not found.")

def safely(fn, *args):
    try:
        return fn(*args)
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        logging.error("AI call failed: %s", type(e).__name__)  # no user text in logs
        raise HTTPException(502, "The AI service failed. Check your API key, model and rate limit.")

@app.post("/api/register")
def register(body: Login):
    auth.register(body.username.strip(), body.password)
    return {}

@app.post("/api/login")
def login(body: Login, response: Response):
    token = auth.login(body.username.strip(), body.password)
    response.set_cookie("session", token, httponly=True, samesite="strict", max_age=86400)
    return {}

@app.post("/api/logout")
def logout(response: Response, session: str | None = Cookie(None)):
    auth.logout(session)
    response.delete_cookie("session")
    return {}

@app.get("/api/state")
def state(uid: int = User):
    docs = query("SELECT id,name,size FROM docs WHERE user_id=?", (uid,))
    msgs = query("SELECT role,text,sources FROM messages WHERE user_id=? ORDER BY id", (uid,))
    return {"docs": [dict(d) for d in docs],
            "messages": [{**dict(m), "sources": json.loads(m["sources"])} for m in msgs]}

@app.post("/api/upload")
def upload(file: UploadFile, uid: int = User):
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES or not data.startswith(b"%PDF"):
        raise HTTPException(400, "Upload a valid PDF of 10 MB or less.")
    doc_id, name = uuid.uuid4().hex, (file.filename or "document.pdf")[-100:]
    chunks = safely(pdf_processor.process, data, {"user_id": uid, "doc_id": doc_id, "name": name})
    safely(vector_store.add, chunks)
    (UPLOADS / f"{doc_id}.pdf").write_bytes(data)
    query("INSERT INTO docs VALUES(?,?,?,?)", (doc_id, uid, name, len(data)))
    return {}

@app.delete("/api/docs/{doc_id}")
def delete(doc_id: str, uid: int = User):
    own_doc(doc_id, uid)
    vector_store.remove(doc_id)
    (UPLOADS / f"{doc_id}.pdf").unlink(missing_ok=True)
    query("DELETE FROM docs WHERE id=?", (doc_id,))
    return {}

@app.get("/api/summary/{doc_id}")
def summary(doc_id: str, mode: str = "summary", uid: int = User):
    own_doc(doc_id, uid)
    if mode not in rag.TASKS:
        raise HTTPException(400, "Unknown summary type.")
    return {"text": safely(rag.summarise, doc_id, mode)}

@app.post("/api/chat")
def chat(body: Question, uid: int = User):
    rows = query("SELECT role,text FROM messages WHERE user_id=? ORDER BY id DESC LIMIT 6", (uid,))
    history = "\n".join(f"{r['role']}: {r['text'][:500]}" for r in reversed(rows))
    reply, sources = safely(rag.answer, body.question, history, uid)
    for role, text, src in (("user", body.question, []), ("assistant", reply, sources)):
        query("INSERT INTO messages(user_id,role,text,sources) VALUES(?,?,?,?)",
              (uid, role, text, json.dumps(src)))
    return {}

@app.delete("/api/chat")
def clear(uid: int = User):
    query("DELETE FROM messages WHERE user_id=?", (uid,))
    return {}

app.mount("/", StaticFiles(directory=ROOT / "frontend", html=True))
