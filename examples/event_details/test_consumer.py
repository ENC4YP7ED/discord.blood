"""Independent offline recurring-event metadata projection oracle.
No recurrence expansion, actual guild/user lookups, scheduling or event actions.
"""
from pathlib import Path
import datetime as dt,itertools,json,re,subprocess,sys
binary=str(Path(sys.argv[1]).resolve())
fixtures=json.loads(r'''{"rule":{"start":"2026-12-28T00:00:00Z","frequency":2,"interval":2,"by_weekday":[0],"by_n_weekday":null,"by_month":null,"by_month_day":null},"exception":{"event_id":"43","event_exception_id":"47","scheduled_start_time":"2027-01-11T00:00:00.000000001Z","scheduled_end_time":"2027-01-11T01:00:00+00:00","is_canceled":false},"core":{"id":"43","guild_id":"42","name":"Fixture event","description":null,"channel_id":"44","creator_id":null,"image":null,"scheduled_start_time":"2026-12-28T00:00:00Z","scheduled_end_time":null,"status":1,"entity_type":1,"entity_id":null,"recurrence_rule":null,"privacy_level":2,"guild_scheduled_event_exceptions":[],"entity_metadata":null},"event":{"id":"43","guild_id":"42","name":"Fixture event","description":null,"channel_id":"44","creator_id":null,"image":null,"scheduled_start_time":"2026-12-28T00:00:00Z","scheduled_end_time":null,"status":1,"entity_type":1,"entity_id":null,"recurrence_rule":{"start":"2026-12-28T00:00:00Z","frequency":2,"interval":2,"by_weekday":[0],"by_n_weekday":null,"by_month":null,"by_month_day":null},"privacy_level":2,"guild_scheduled_event_exceptions":[{"event_id":"43","event_exception_id":"47","scheduled_start_time":"2027-01-11T00:00:00.000000001Z","scheduled_end_time":"2027-01-11T01:00:00+00:00","is_canceled":false}],"entity_metadata":null},"external":{"id":"45","guild_id":"42","name":"Fixture event","description":null,"channel_id":null,"creator_id":null,"image":null,"scheduled_start_time":"2026-12-28T00:00:00Z","scheduled_end_time":"2026-12-28T01:00:00Z","status":1,"entity_type":3,"entity_id":null,"recurrence_rule":null,"privacy_level":2,"guild_scheduled_event_exceptions":[],"entity_metadata":{"location":"Fixture location"}}}''')
rule,exception,core,event,external=(fixtures[k] for k in ("rule","exception","core","event","external"))
def run(*mode,body=None,raw=None):
    data=raw if raw is not None else (json.dumps(body,ensure_ascii=False,allow_nan=False).encode() if mode[0].endswith("-response") else None)
    p=subprocess.run([binary,*mode],input=data,capture_output=True,timeout=5)
    if p.returncode:
        assert not p.stdout.strip(),(mode,p.stdout)
        return None
    return json.loads(p.stdout)
def without(x,*keys):return {k:v for k,v in x.items() if k not in keys}
def instant(s):
    if s is None:return None
    m=re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:\.(\d{1,9}))?(Z|[+-]\d{2}:\d{2})",s,re.ASCII)
    assert m,s
    y,mo,d,h,mi,se=map(int,m.groups()[:6])
    ordinal=dt.date(y,mo,d).toordinal()-dt.date(1970,1,1).toordinal()
    zone=m[8]
    offset=0 if zone=="Z" else (1 if zone[0]=="+" else -1)*(int(zone[1:3])*3600+int(zone[4:6])*60)
    return dict(utc_seconds=ordinal*86400+h*3600+mi*60+se-offset,nanoseconds=int((m[7] or "").ljust(9,"0") or "0"))
ropt=("end","by_year_day","count")
def project_rule(x):
    out={**{k:x.get(k) for k in ropt},**{k:v for k,v in x.items() if k in set(rule)|set(ropt)}}
    if out["by_n_weekday"] is not None:out["by_n_weekday"]=[{"n":z["n"],"day":z["day"]} for z in out["by_n_weekday"]]
    return dict(rule=out,present={k:k in x for k in ropt},start_instant=instant(x["start"]),end_instant=instant(x.get("end")))
def project_exc(x):
    return dict(exception={k:v for k,v in x.items() if k in exception},start=instant(x["scheduled_start_time"]),end=instant(x["scheduled_end_time"]))
opt=("description","creator_id","creator","image","user_count")
user_optional=("bot","system","banner","accent_color","avatar_decoration_data","collectibles")
def project_core(x):
    keys=(set(core)-{"recurrence_rule","guild_scheduled_event_exceptions"})|set(opt)
    out={**{k:None for k in opt},**{k:v for k,v in x.items() if k in keys}}
    u=out["creator"]
    if u is not None:out["creator"]={**{k:None for k in user_optional},**u}
    if out["entity_metadata"] is not None:out["entity_metadata"]={"location":out["entity_metadata"]["location"]}
    return dict(event=out,present={**{k:k in x for k in ("creator_id","description","image")},"exceptions_empty_present":x.get("guild_scheduled_event_exceptions")==[],"rsvp_null_present":"user_rsvp" in x},
                start=instant(x["scheduled_start_time"]),end=instant(x["scheduled_end_time"]),
                creator_presence=None if u is None else {k:k in u for k in user_optional[2:]})
def detail(x):
    return dict(core=project_core(x),recurrence=None if x["recurrence_rule"] is None else project_rule(x["recurrence_rule"]),
                exceptions=[project_exc(z) for z in x["guild_scheduled_event_exceptions"]] if "guild_scheduled_event_exceptions" in x else None)
def collection(xs):return {"events":None if xs is None else [detail(x) for x in xs]}
rpos=[rule,dict(rule,end=None,by_year_day=None,count=None),dict(rule,end="2026-12-28T01:00:00+01:00",count=2147483647),
      dict(rule,start="0001-01-01T00:00:00+23:59",end="9999-12-31T23:59:59.999999999-23:59"),
      dict(rule,frequency=0,by_weekday=None,by_month=[1],by_month_day=[-1]),
      dict(rule,frequency=1,by_weekday=None,by_n_weekday=[{"n":5,"day":6,"future":1}]),
      dict(rule,frequency=3,interval=1,by_weekday=list(range(7))),
      dict(rule,by_weekday=[],by_n_weekday=[],by_month=[],by_month_day=[],by_year_day=[]),
      dict(rule,by_weekday=list(range(7)),by_n_weekday=[{"n":1,"day":i} for i in range(7)],by_month=list(range(1,13)),by_month_day=[-1]+list(range(1,32)),by_year_day=list(range(1,129)),count=1),
      dict(rule,by_year_day=[364],interval=2147483647),dict(rule,future=True)]
rpos += [dict(rule,frequency=t,interval=1) for t in range(4)]
rpos += [dict(rule,by_n_weekday=[{"n":n,"day":d}],by_weekday=None) for n,d in itertools.product(range(1,6),range(7))]
for x in rpos:
    got=run("scheduled-event-recurrence-response",body=x);assert got==project_rule(x),(got,x)
rneg=[None,[],{}]
for key in rule:rneg.append(without(rule,key))
for k,vs in {"start":[None,42,"2026-02-29T00:00:00Z"],"end":[42,"2026-12-28T00:59:59+01:00","2026-01-01T00:00:00Z"],
             "frequency":[None,True,-1,4,0.5,"2"],"interval":[None,True,0,-1,2147483648,1.5],
             "by_weekday":[{},[None],[True],[-1],[7],[0,0],list(range(8))],
             "by_n_weekday":[{},[None],[{}],[{"n":0,"day":0}],[{"n":6,"day":0}],[{"n":1,"day":7}],[{"n":1,"day":-1}],
                              [{"n":True,"day":0}],[{"n":1,"day":True}],[{"n":1,"day":0},{"n":1,"day":0}],
                              [{"n":n,"day":0} for n in range(8)]],
             "by_month":[{},[None],[0],[13],[1,1],list(range(1,14))],
             "by_month_day":[{},[None],[True],[-2],[0],[32],[-1,-1],list(range(1,34))],
             "by_year_day":[{},[None],[True],[-1],[0],[365],[1,1],list(range(1,130))],
             "count":[True,0,-1,2147483648,0.5,"1"]}.items():
    rneg.extend(dict(rule,**{k:v}) for v in vs)
for x in rneg:assert run("scheduled-event-recurrence-response",body=x) is None,x
xpos=[exception,dict(exception,scheduled_start_time=None,scheduled_end_time=None,is_canceled=True),
      dict(exception,scheduled_start_time=None),dict(exception,scheduled_end_time=None),
      dict(exception,event_id="18446744073709551615",event_exception_id="0"),
      dict(exception,scheduled_start_time="1970-01-01T01:30:00+01:30",scheduled_end_time="1970-01-01T00:00:00.000000001Z"),
      dict(exception,is_canceled=True,future=1)]
for x in xpos:assert run("scheduled-event-exception-response",body=x)==project_exc(x),x
xneg=[None,[],{}]
for k in exception:xneg.append(without(exception,k))
for k,vs in {"event_id":[None,42,"01","1/2","18446744073709551616"],"event_exception_id":[None,42,"01","18446744073709551616"],
             "scheduled_start_time":[42,"2026-02-29T00:00:00Z","2027-01-12T00:00:00Z"],
             "scheduled_end_time":[42,"2026-02-29T00:00:00Z","2027-01-11T00:00:00.000000001Z","2027-01-11T01:00:00+01:00"],
             "is_canceled":[None,0,1,"true"]}.items():
    xneg.extend(dict(exception,**{k:v}) for v in vs)
for x in xneg:assert run("scheduled-event-exception-response",body=x) is None,x
dpos=[event,core,external,without(event,"guild_scheduled_event_exceptions"),dict(event,guild_scheduled_event_exceptions=[]),
      dict(event,guild_scheduled_event_exceptions=[dict(exception,event_exception_id=str(i)) for i in range(128)]),
      dict(event,recurrence_rule=dict(rule,by_year_day=[364],count=None),user_rsvp=None),
      dict(event,guild_scheduled_event_exceptions=[dict(exception,scheduled_start_time=None,scheduled_end_time=None,is_canceled=True)]),
      without(core,"guild_scheduled_event_exceptions","description","creator_id","image")]
for x in dpos:
    got=run("scheduled-event-details-response",body=x);assert got==detail(x),(got,x)
dneg=[None,[],{},without(event,"recurrence_rule"),dict(event,recurrence_rule=None),
      dict(event,recurrence_rule={}),dict(event,recurrence_rule=dict(rule,interval=0)),
      dict(event,guild_scheduled_event_exceptions=None),dict(event,guild_scheduled_event_exceptions={}),
      dict(event,guild_scheduled_event_exceptions=[None]),dict(event,guild_scheduled_event_exceptions=[dict(exception,event_id="44")]),
      dict(event,guild_scheduled_event_exceptions=[exception,exception]),
      dict(event,guild_scheduled_event_exceptions=[dict(exception,event_exception_id=str(i)) for i in range(129)]),
      dict(event,user_rsvp={}),dict(event,entity_type=0),dict(event,entity_metadata={}),dict(event,channel_id=None)]
for x in dneg:assert run("scheduled-event-details-response",body=x) is None,x
lpos=[None,[],[event],[event,external],[dict(event,id=str(i),guild_scheduled_event_exceptions=[dict(exception,event_id=str(i))]) for i in range(32)]]
lneg=[{},[None],[event,event],[dict(event,guild_id="44")],[event,dict(external,recurrence_rule={})],
      [event,dict(external,guild_scheduled_event_exceptions=[exception])]]
for x in lpos:assert run("scheduled-event-details-list-response","42",body=x)==collection(x),x
for x in lneg:assert run("scheduled-event-details-list-response","42",body=x) is None,x
assert run("scheduled-event-details-list-response","04",body=[]) is None
rw=json.dumps(rule,separators=(",",":"));ew=json.dumps(exception,separators=(",",":"));dw=json.dumps(event,separators=(",",":"))
raw_cases=[("scheduled-event-recurrence-response",rw[:-1]),("scheduled-event-recurrence-response",rw.replace('"frequency":2','"frequency":2,"frequency":3')),
           ("scheduled-event-recurrence-response",rw.replace('"start":"2026-12-28T00:00:00Z"','"start":"\\ud800"')),
           ("scheduled-event-recurrence-response",rw.replace('"start":"2026-12-28T00:00:00Z"','"start":"'+("x"*65536)+'"')),
           ("scheduled-event-recurrence-response",rw.replace('"by_weekday":[0]','"by_weekday":[0],"future":{"k":1,"k":2}')),
           ("scheduled-event-exception-response",ew.replace('"event_id":"43"','"event_id":"43","event_id":"44"')),
           ("scheduled-event-details-response",dw.replace('"event_exception_id":"47"','"event_exception_id":"47","event_exception_id":"48"')),
           ("scheduled-event-details-response",dw.replace('"status":1','"status":1,"future":'+("["*17)+("]"*17)))]
for mode,raw in raw_cases:assert run(mode,raw=raw.encode()) is None
def outcome(kind,code=0,response=None):return dict(kind=kind,code=code,retry_after_ms=0,**{"global":False},response=response)
cases=[
(("scheduled-event-details-list-demo","42","true"),outcome("ok",response=collection([event,external]))),
(("scheduled-event-details-list-demo","42","false"),outcome("ok",response=collection([event,external]))),
(("scheduled-event-details-list-demo","43","none"),outcome("malformed")),
(("scheduled-event-details-list-demo","44","none"),outcome("ok",response=collection(None))),
(("scheduled-event-details-list-demo","04","none"),outcome("invalid_id")),
(("scheduled-event-details-demo","42","43","true"),outcome("ok",response=detail(event))),
(("scheduled-event-details-demo","42","43","false"),outcome("ok",response=detail(event))),
(("scheduled-event-details-demo","42","44","none"),outcome("malformed")),
(("scheduled-event-details-demo","43","43","none"),outcome("malformed")),
(("scheduled-event-details-demo","42","45","none"),outcome("ok",response=detail(external))),
(("scheduled-event-details-demo","42","47","none"),outcome("stop",50001)),
(("scheduled-event-details-demo","42","04","none"),outcome("invalid_id"))]
for args,want in cases:assert run(*args)==want,args
print(f"Scheduled Event recurrence metadata: {len(rpos)}/{len(rpos)} exact, {len(rneg)}/{len(rneg)} invalid")
print(f"Scheduled Event exception metadata: {len(xpos)}/{len(xpos)} exact, {len(xneg)}/{len(xneg)} invalid")
print(f"Scheduled Event detailed response: {len(dpos)}/{len(dpos)} exact, {len(dneg)}/{len(dneg)} invalid")
print(f"Scheduled Event detailed nullable list: {len(lpos)}/{len(lpos)} exact, {len(lneg)+1}/{len(lneg)+1} invalid")
print(f"Scheduled Event detail raw controls: {len(raw_cases)}/{len(raw_cases)}; synthetic facades: {len(cases)}/{len(cases)} exact")
