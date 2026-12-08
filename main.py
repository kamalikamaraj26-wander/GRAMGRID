from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select
from .config import settings
from .database import Base, engine, get_db
from .models import User, Complaint, WorkUpdate, PublicAsset, AuditLog
from .schemas import RegisterIn, LoginIn, ComplaintIn, AssignIn, WorkUpdateIn, AssetIn
from .security import hash_password, verify_password, create_token, current_user, require_roles
from datetime import datetime, timezone
import secrets
Base.metadata.create_all(bind=engine)
app = FastAPI(title=settings.app_name, version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in settings.cors_origins.split(",")], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
def user_out(u): return {"id":u.id,"name":u.name,"email":u.email,"role":u.role}
def complaint_out(c):
    return {"id":c.id,"complaint_code":c.complaint_code,"title":c.title,"description":c.description,"category":c.category,"location_text":c.location_text,"status":c.status,"priority":c.priority,"citizen":c.citizen.name if c.citizen else None,"worker":c.worker.name if c.worker else None,"is_demo":c.is_demo,"created_at":c.created_at.isoformat()}
@app.get("/api/health")
def health(): return {"status":"OK","app":settings.app_name,"database":"configured"}
@app.get("/api/integrations/health")
def integrations():
    return {"gemini":{"status":"NOT CONFIGURED" if not settings.gemini_api_key else "CONFIGURED_NOT_VERIFIED"},"earth_engine":{"status":"NOT CONFIGURED" if not settings.earth_engine_project or not settings.earth_engine_service_account_email else "CONFIGURED_NOT_VERIFIED"},"nasa_firms":{"status":"NOT CONFIGURED" if not settings.firms_map_key else "CONFIGURED_NOT_VERIFIED"},"sms":{"status":"NOT CONFIGURED"},"whatsapp":{"status":"NOT CONFIGURED"}}
@app.post("/api/auth/register")
def register(data: RegisterIn, db: Session=Depends(get_db)):
    if db.scalar(select(User).where(User.email==data.email)): raise HTTPException(409,"Email already registered")
    u=User(name=data.name,email=data.email,password_hash=hash_password(data.password),role=data.role)
    db.add(u); db.commit(); db.refresh(u)
    return {"access_token":create_token(u),"token_type":"bearer","user":user_out(u)}
@app.post("/api/auth/login")
def login(data: LoginIn, db: Session=Depends(get_db)):
    u=db.scalar(select(User).where(User.email==data.email))
    if not u or not verify_password(data.password,u.password_hash): raise HTTPException(401,"Incorrect email or password")
    return {"access_token":create_token(u),"token_type":"bearer","user":user_out(u)}
@app.get("/api/auth/me")
def me(u: User=Depends(current_user)): return user_out(u)
@app.get("/api/complaints")
def complaints(db: Session=Depends(get_db), u: User=Depends(current_user)):
    q=select(Complaint).order_by(Complaint.created_at.desc())
    if u.role=="VILLAGER": q=q.where(Complaint.citizen_id==u.id)
    if u.role=="WORKER": q=q.where(Complaint.assigned_worker_id==u.id)
    return [complaint_out(c) for c in db.scalars(q).all()]
@app.post("/api/complaints")
def create_complaint(data: ComplaintIn, db: Session=Depends(get_db), u: User=Depends(current_user)):
    code="GG-"+datetime.now(timezone.utc).strftime("%y%m%d")+"-"+secrets.token_hex(3).upper()
    c=Complaint(complaint_code=code,**data.model_dump(),citizen_id=u.id)
    db.add(c); db.flush(); db.add(AuditLog(actor_id=u.id,action="COMPLAINT_CREATED",entity="complaint",entity_id=c.id)); db.commit(); db.refresh(c)
    return complaint_out(c)
@app.post("/api/complaints/{complaint_id}/assign")
def assign(complaint_id:int, data:AssignIn, db:Session=Depends(get_db), admin:User=Depends(require_roles("ADMIN"))):
    c=db.get(Complaint,complaint_id); w=db.get(User,data.worker_id)
    if not c: raise HTTPException(404,"Complaint not found")
    if not w or w.role!="WORKER": raise HTTPException(400,"Choose a valid field worker")
    c.assigned_worker_id=w.id; c.priority=data.priority; c.status="ASSIGNED"
    db.add(AuditLog(actor_id=admin.id,action="WORKER_ASSIGNED",entity="complaint",entity_id=c.id)); db.commit(); db.refresh(c)
    return complaint_out(c)
@app.post("/api/complaints/{complaint_id}/updates")
def update_task(complaint_id:int,data:WorkUpdateIn,db:Session=Depends(get_db),worker:User=Depends(require_roles("WORKER"))):
    c=db.get(Complaint,complaint_id)
    if not c: raise HTTPException(404,"Complaint not found")
    if c.assigned_worker_id!=worker.id: raise HTTPException(403,"Task is not assigned to you")
    if data.status=="REWORK_REQUIRED": raise HTTPException(400,"Only administrators can request rework")
    c.status=data.status
    db.add(WorkUpdate(complaint_id=c.id,worker_id=worker.id,status=data.status,note=data.note))
    db.add(AuditLog(actor_id=worker.id,action="TASK_UPDATED",entity="complaint",entity_id=c.id)); db.commit(); db.refresh(c)
    return complaint_out(c)
@app.post("/api/complaints/{complaint_id}/verify")
def verify(complaint_id:int,decision:str,db:Session=Depends(get_db),admin:User=Depends(require_roles("ADMIN"))):
    c=db.get(Complaint,complaint_id)
    if not c: raise HTTPException(404,"Complaint not found")
    if decision not in ("APPROVED","REWORK"): raise HTTPException(400,"Decision must be APPROVED or REWORK")
    c.status="COMPLETED" if decision=="APPROVED" else "REWORK_REQUIRED"
    db.add(AuditLog(actor_id=admin.id,action=f"VERIFICATION_{decision}",entity="complaint",entity_id=c.id)); db.commit(); db.refresh(c)
    return complaint_out(c)
@app.get("/api/workers")
def workers(db:Session=Depends(get_db), admin:User=Depends(require_roles("ADMIN"))):
    return [user_out(u) for u in db.scalars(select(User).where(User.role=="WORKER")).all()]
@app.get("/api/assets")
def assets(db:Session=Depends(get_db), u:User=Depends(current_user)):
    return [{"id":a.id,"asset_code":a.asset_code,"name":a.name,"category":a.category,"location_text":a.location_text,"condition":a.condition,"is_demo":a.is_demo} for a in db.scalars(select(PublicAsset)).all()]
@app.post("/api/assets")
def add_asset(data:AssetIn,db:Session=Depends(get_db),admin:User=Depends(require_roles("ADMIN"))):
    if db.scalar(select(PublicAsset).where(PublicAsset.asset_code==data.asset_code)): raise HTTPException(409,"Asset code exists")
    a=PublicAsset(**data.model_dump()); db.add(a); db.commit(); db.refresh(a)
    return {"id":a.id,"asset_code":a.asset_code,"name":a.name,"category":a.category,"location_text":a.location_text,"condition":a.condition,"is_demo":a.is_demo}
@app.get("/api/dashboard/summary")
def summary(db:Session=Depends(get_db),u:User=Depends(current_user)):
    q=select(Complaint)
    if u.role=="VILLAGER": q=q.where(Complaint.citizen_id==u.id)
    if u.role=="WORKER": q=q.where(Complaint.assigned_worker_id==u.id)
    rows=db.scalars(q).all()
    return {"total":len(rows),"new":sum(x.status=="NEW" for x in rows),"in_progress":sum(x.status in ("ASSIGNED","ACCEPTED","IN_PROGRESS") for x in rows),"completed":sum(x.status=="COMPLETED" for x in rows),"demo_data":any(x.is_demo for x in rows)}
