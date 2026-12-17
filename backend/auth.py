import hashlib, secrets, time
import bcrypt
from fastapi import Cookie, HTTPException
from database import query

def _hash(token):
    return hashlib.sha256(token.encode()).hexdigest()

def register(username, password):
    if len(username) < 3 or not 8 <= len(password.encode()) <= 72:
        raise HTTPException(400, "Use a username of 3+ and a password of 8-72 characters.")
    if query("SELECT 1 FROM users WHERE username=?", (username,)):
        raise HTTPException(400, "That username is taken.")
    query("INSERT INTO users(username,password) VALUES(?,?)",
          (username, bcrypt.hashpw(password.encode(), bcrypt.gensalt())))

def login(username, password):
    rows = query("SELECT * FROM users WHERE username=?", (username,))
    if not rows or len(password.encode()) > 72 or not bcrypt.checkpw(password.encode(), rows[0]["password"]):
        raise HTTPException(401, "Wrong username or password.")
    token = secrets.token_urlsafe(32)
    query("INSERT INTO sessions VALUES(?,?,?)", (_hash(token), rows[0]["id"], time.time() + 86400))
    return token

def logout(token):
    query("DELETE FROM sessions WHERE token=?", (_hash(token or ""),))

def current_user(session: str | None = Cookie(None)) -> int:
    rows = query("SELECT user_id FROM sessions WHERE token=? AND expires>?",
                 (_hash(session or ""), time.time()))
    if not rows:
        raise HTTPException(401, "Please log in.")
    return rows[0]["user_id"]
