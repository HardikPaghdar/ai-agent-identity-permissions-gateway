import os, secrets, time, hmac
import jwt
from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
from threading import Lock
app=FastAPI(title="Agent Identity Gateway")
KEY=os.getenv("JWT_SECRET") or secrets.token_hex(32)
CLIENT_SECRET=os.getenv("DEMO_CLIENT_SECRET") or secrets.token_urlsafe(24)
POLICY={"reader":{"read"},"operator":{"read","draft","payment"}}
audit=[]
revoked=set()
pending={}
lock=Lock()
class Token(BaseModel):
    agent: str
    secret: str
class Action(BaseModel):
    tool: str
class Review(BaseModel):
    approved: bool
def identity(header):
    try:
        scheme,token=header.split(" ",1)
        if scheme.lower()!="bearer": raise ValueError()
        claims=jwt.decode(token,KEY,algorithms=["HS256"],audience="demo-tools",issuer="demo-gateway",options={"require":["exp","sub","jti"]})
        if claims["jti"] in revoked or claims["sub"] not in POLICY: raise ValueError()
        return claims
    except Exception: raise HTTPException(401,"Invalid or expired token")
@app.post("/api/token")
def token(body:Token):
    if not hmac.compare_digest(body.secret.encode(),CLIENT_SECRET.encode()) or body.agent not in POLICY: raise HTTPException(401,"Invalid credentials")
    now=int(time.time())
    return {"access_token":jwt.encode({"sub":body.agent,"iss":"demo-gateway","aud":"demo-tools","iat":now,"exp":now+300,"jti":secrets.token_hex(16)},KEY,algorithm="HS256"),"token_type":"bearer","expires_in":300}
@app.post("/api/tools")
def tool(body:Action,authorization:str=Header(default="")):
    with lock:
        c=identity(authorization)
        decision="deny" if body.tool not in POLICY[c["sub"]] else "review" if body.tool=="payment" else "allow"
        event={"id":secrets.token_hex(8),"agent":c["sub"],"tool":body.tool,"decision":decision,"executed":False}
        audit.append(event)
        if decision=="review": pending[event["id"]]=event
        if decision=="deny": raise HTTPException(403,"Permission denied")
        return event
@app.post("/api/review/{event_id}")
def review(event_id:str,body:Review,x_reviewer_secret:str=Header(default="")):
    secret=os.getenv("DEMO_REVIEWER_SECRET")
    if not secret or not hmac.compare_digest(secret.encode(),x_reviewer_secret.encode()): raise HTTPException(403,"Reviewer credential required")
    with lock:
        event=pending.pop(event_id,None)
        if not event: raise HTTPException(404,"No pending action")
        result={**event,"decision":"approved" if body.approved else "rejected"}
        audit.append(result)
        return result
@app.post("/api/revoke")
def revoke(authorization:str=Header(default="")):
    with lock: revoked.add(identity(authorization)["jti"])
    return {"revoked":True}
@app.get("/api/audit")
def history(authorization:str=Header(default="")):
    with lock:
        c=identity(authorization)
        return [e for e in audit if e["agent"]==c["sub"]]

from pathlib import Path
from fastapi.responses import HTMLResponse
@app.get("/")
def dashboard(): return HTMLResponse(Path(__file__).with_name("dashboard.html").read_text())
@app.get("/health")
def health(): return {"status":"ok"}
