from datetime import datetime, timedelta
from .algorithms.interval_tree import IntervalTree
from .algorithms.segment_tree import SegmentTree
from .algorithms.union_tree import UnionTree

def parse(c):
    c=dict(c)
    c["start_dt"]=datetime.fromisoformat(c["start"])
    c["end_dt"]=datetime.fromisoformat(c["end"])
    return c

class Scheduler:
    def __init__(self, campaigns):
        self.campaigns=[parse(c) for c in campaigns]
        self.interval=IntervalTree()
        for c in self.campaigns: self.interval.insert(c)
        self.union=UnionTree(); self.union.rebuild(self.campaigns)
        self._build_segment()
    def _build_segment(self):
        # Calendar is minute-granular and anchored to the first campaign's month.
        if self.campaigns:
            first=min(c["start_dt"] for c in self.campaigns)
            self.month_start=first.replace(day=1,hour=0,minute=0,second=0,microsecond=0)
        else:
            now=datetime.now()
            self.month_start=now.replace(day=1,hour=0,minute=0,second=0,microsecond=0)
        y=self.month_start.year; m=self.month_start.month
        self.month_end=(datetime(y+1,1,1) if m==12 else datetime(y,m+1,1))
        self.minutes=int((self.month_end-self.month_start).total_seconds()//60)
        self.segment=SegmentTree(self.minutes)
        for c in self.campaigns:
            s=max(0,int((c["start_dt"]-self.month_start).total_seconds()//60))
            e=min(self.minutes,int((c["end_dt"]-self.month_start).total_seconds()//60))
            if s<e: self.segment.add(s,e,c["id"])
    def conflicts(self, start, end):
        return self.interval.overlaps(start.isoformat(),end.isoformat())
    def live_at(self, t):
        if t.tzinfo: # This demo stores local, timezone-naive ISO datetimes.
            t=t.replace(tzinfo=None)
        p=int((t-self.month_start).total_seconds()//60)
        ids=self.segment.query(p)
        return [c for c in self.campaigns if c["id"] in ids and c["start_dt"]<=t<c["end_dt"]]
    def merged(self):
        return [{"start":s,"end":e} for s,e in self.union.intervals]
    def gaps(self):
        return [{"start":s,"end":e} for s,e in self.union.gaps(self.month_start,self.month_end)]
