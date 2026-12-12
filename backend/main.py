from __future__ import annotations
import json, os, uuid
from datetime import datetime, timezone
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ConfigDict
from .db import init_db, connect, add_audit
from .risk import evaluate
from .security import issue_demo_token, current_actor, require_roles, DEMO_MODE
app = FastAPI(title="FINZANJIR API", version="0.1.0", description="Explainable risk signals and human-reviewed cases. Not a bank decision engine.")
origins = [x.strip() for x in os.getenv("FINZANJIR_CORS_ORIGINS", "http://localhost:5173").split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["GET","POST"], allow_headers=["Authorization","Content-Type"])
@app.on_event("startup")
def startup(): init_db()
def now(): return datetime.now(timezone.utc).isoformat()
class TransactionInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    transaction_ref: str = Field(min_length=3, max_length=80)
    amount: float = Field(gt=0, le=1_000_000_000)
    currency: str = Field(default="UZS", min_length=3, max_length=3)
    customer_baseline_amount: float | None = Field(default=None, gt=0)
    is_new_device: bool | None = None
    geo_distance_km: float | None = Field(default=None, ge=0, le=25000)
    transactions_10m: int | None = Field(default=None, ge=0, le=10000)
    failed_auth_24h: int | None = Field(default=None, ge=0, le=10000)
    new_beneficiary: bool | None = None
    unusual_hour: bool | None = None
    data_quality: str | None = Field(default=None, pattern="^(good|fair|poor)$")
    source_id: str = Field(min_length=2, max_length=100)
    source_timestamp: str = Field(min_length=10, max_length=50)
    evidence_reference: str | None = Field(default=None, max_length=120)
class ReviewInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    disposition: str = Field(pattern="^(needs_more_evidence|not_suspicious|escalate_to_bank)$")
    note: str = Field(min_length=5, max_length=1500)
@app.get("/health")
def health(): return {"ok": True, "service": "FINZANJIR", "version": "0.1.0", "mode": "demo" if DEMO_MODE else "restricted"}
@app.post("/api/v1/demo/session")
def demo_session(role: str = "analyst"):
    return {"access_token": issue_demo_token(role), "token_type": "bearer", "expires_in": 3600, "notice": "Synthetic demo identity only. Do not use real bank or customer data."}
@app.post("/api/v1/transactions/analyze")
def analyze_transaction(body: TransactionInput, actor=Depends(current_actor)):
    result = evaluate(body.model_dump())
    case_id, timestamp = str(uuid.uuid4()), now()
    status = "open" if result.score >= 61 else "monitor" if result.score >= 31 else "low_signal"
    with connect() as c:
        c.execute("INSERT INTO cases(id,tenant_id,transaction_ref,risk_score,risk_band,confidence,status,reasons_json,missing_json,source_id,source_timestamp,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)", (case_id, actor["tenant"], body.transaction_ref, result.score, result.band, result.confidence, status, json.dumps(result.reasons, ensure_ascii=False), json.dumps(result.missing_context), body.source_id, body.source_timestamp, timestamp, timestamp))
        add_audit(c, actor["tenant"], actor["sub"], "risk_signal_created", "case", case_id, json.dumps({"score":result.score,"band":result.band,"source_id":body.source_id,"synthetic":actor.get("demo",False)}), timestamp)
    return {"case_id":case_id,"transaction_ref":body.transaction_ref,"risk_score":result.score,"risk_band":result.band,"confidence":result.confidence,"status":status,"reasons":result.reasons,"missing_context":result.missing_context,"evidence":{"source_id":body.source_id,"source_timestamp":body.source_timestamp,"evidence_reference":body.evidence_reference,"data_quality":body.data_quality},"decision_boundary":result.interpretation}
@app.get("/api/v1/cases")
def list_cases(limit: int = 50, actor=Depends(current_actor)):
    if limit < 1 or limit > 100: raise HTTPException(400,"limit 1..100 bo‘lishi kerak")
    with connect() as c: rows=c.execute("SELECT * FROM cases WHERE tenant_id=? ORDER BY created_at DESC LIMIT ?",(actor["tenant"],limit)).fetchall()
    return {"items":[{**dict(r),"reasons":json.loads(r["reasons_json"]),"missing_context":json.loads(r["missing_json"])} for r in rows]}
@app.get("/api/v1/cases/{case_id}")
def get_case(case_id: str, actor=Depends(current_actor)):
    with connect() as c:
        row=c.execute("SELECT * FROM cases WHERE id=? AND tenant_id=?",(case_id,actor["tenant"])).fetchone()
        if not row: raise HTTPException(404,"Case topilmadi")
        reviews=c.execute("SELECT reviewer_id,disposition,note,created_at FROM reviews WHERE case_id=? AND tenant_id=? ORDER BY created_at",(case_id,actor["tenant"])).fetchall()
    item=dict(row); item["reasons"]=json.loads(item.pop("reasons_json")); item["missing_context"]=json.loads(item.pop("missing_json")); item["reviews"]=[dict(x) for x in reviews]
    return item
@app.post("/api/v1/cases/{case_id}/review")
def review_case(case_id: str, body: ReviewInput, actor=Depends(require_roles("reviewer","admin"))):
    timestamp, review_id = now(), str(uuid.uuid4())
    with connect() as c:
        row=c.execute("SELECT id FROM cases WHERE id=? AND tenant_id=?",(case_id,actor["tenant"])).fetchone()
        if not row: raise HTTPException(404,"Case topilmadi")
        c.execute("INSERT INTO reviews(id,case_id,tenant_id,reviewer_id,disposition,note,created_at) VALUES(?,?,?,?,?,?,?)",(review_id,case_id,actor["tenant"],actor["sub"],body.disposition,body.note,timestamp))
        c.execute("UPDATE cases SET status=?,updated_at=? WHERE id=? AND tenant_id=?",(body.disposition,timestamp,case_id,actor["tenant"]))
        add_audit(c,actor["tenant"],actor["sub"],"human_review_recorded","case",case_id,json.dumps({"review_id":review_id,"disposition":body.disposition},ensure_ascii=False),timestamp)
    return {"ok":True,"review_id":review_id,"case_id":case_id,"disposition":body.disposition,"notice":"Bu ichki ko‘rib chiqish qaydi. Bank bloklash yoki boshqa yakuniy qarori emas."}
@app.get("/api/v1/audit")
def audit_log(limit: int = 100, actor=Depends(require_roles("reviewer","admin"))):
    if limit < 1 or limit > 200: raise HTTPException(400,"limit 1..200 bo‘lishi kerak")
    with connect() as c: rows=c.execute("SELECT id,actor_id,action,object_type,object_id,details_json,created_at FROM audit_events WHERE tenant_id=? ORDER BY id DESC LIMIT ?",(actor["tenant"],limit)).fetchall()
    items=[]
    for r in rows:
        item=dict(r); item["details"]=json.loads(item.pop("details_json")); items.append(item)
    return {"items":items}
