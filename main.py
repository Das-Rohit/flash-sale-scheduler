from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from datetime import datetime
from . import database
from .models import CampaignIn
from .services import Scheduler

app=FastAPI(title="Flash Sale Scheduler", version="1.0.0",
            description="Interval tree, segment tree and interval-union calendar demo.")
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_methods=["*"],allow_headers=["*"])
database.init_db()

def scheduler(): return Scheduler(database.all_campaigns())
def clean(c): return {k:c[k] for k in ("id","name","start","end","banner")}

@app.get("/api/health")
def health(): return {"status":"ok"}
@app.get("/api/campaigns")
def campaigns(): return [clean(c) for c in database.all_campaigns()]

@app.post("/api/campaigns",status_code=201)
def add_campaign(payload:CampaignIn):
    data=payload.model_dump()
    start=data["start"].replace(tzinfo=None).isoformat()
    end=data["end"].replace(tzinfo=None).isoformat()
    before=scheduler()
    conflicts=before.conflicts(datetime.fromisoformat(start),datetime.fromisoformat(end))
    cid=database.insert_campaign({"name":data["name"],"start":start,"end":end,"banner":data["banner"]})
    created=next(c for c in database.all_campaigns() if c["id"]==cid)
    return {"campaign":clean(created),"conflicts":[clean(c) for c in conflicts],
            "message":"Campaign created. Conflicts are informational; overlapping campaigns are allowed."}

@app.delete("/api/campaigns/{cid}")
def cancel_campaign(cid:int):
    if not database.delete_campaign(cid): raise HTTPException(404,"Campaign not found")
    return {"message":f"Campaign {cid} cancelled."}

@app.get("/api/live")
def live(at:str):
    try: t=datetime.fromisoformat(at)
    except ValueError: raise HTTPException(400,"Use ISO date/time, e.g. 2027-01-15T12:30")
    return {"at":at,"campaigns":[clean(c) for c in scheduler().live_at(t)]}

@app.get("/api/calendar")
def calendar():
    s=scheduler()
    return {"month_start":s.month_start.isoformat(),"month_end":s.month_end.isoformat(),
            "campaigns":[clean(c) for c in database.all_campaigns()],
            "merged_periods":s.merged(),"full_price_gaps":s.gaps()}

FRONT=Path(__file__).resolve().parent.parent/"frontend"
app.mount("/",StaticFiles(directory=FRONT,html=True),name="frontend")
