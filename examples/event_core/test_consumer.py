"""Independent offline nonrecurring scheduled-event metadata and timestamp oracle.
No actual guild lookup, user RSVP, event scheduling or mutation.
"""
from pathlib import Path
import calendar,datetime as dt,itertools,json,random,re,subprocess,sys
binary=str(Path(sys.argv[1]).resolve())
fixtures=json.loads(r'''{"stage":{"id":"43","guild_id":"42","name":"Fixture event","description":null,"channel_id":"44","creator_id":null,"image":null,"scheduled_start_time":"2026-12-28T00:00:00Z","scheduled_end_time":null,"status":1,"entity_type":1,"entity_id":null,"recurrence_rule":null,"privacy_level":2,"guild_scheduled_event_exceptions":[],"entity_metadata":null},"external":{"id":"45","guild_id":"42","name":"Fixture event","description":null,"channel_id":null,"creator_id":null,"image":null,"scheduled_start_time":"2026-12-28T00:00:00Z","scheduled_end_time":"2026-12-28T01:00:00.000000001Z","status":1,"entity_type":3,"entity_id":null,"recurrence_rule":null,"privacy_level":2,"guild_scheduled_event_exceptions":[],"entity_metadata":{"location":"Fixture location"},"user_count":1},"voice":{"id":"46","guild_id":"42","name":"Fixture event","description":null,"channel_id":"44","creator_id":null,"image":null,"scheduled_start_time":"2026-12-28T00:00:00Z","scheduled_end_time":"2026-12-28T02:00:00+01:00","status":1,"entity_type":2,"entity_id":null,"recurrence_rule":null,"privacy_level":2,"guild_scheduled_event_exceptions":[],"entity_metadata":null},"creator":{"id":"47","username":"fixture","avatar":null,"discriminator":"0","public_flags":0,"flags":0,"global_name":null,"primary_guild":null}}''')
stage,external,voice,creator=(fixtures[k] for k in ("stage","external","voice","creator"))
def run(*mode,body=None,raw=None):
    data=raw if raw is not None else (json.dumps(body,ensure_ascii=False,allow_nan=False).encode() if mode[0].endswith("-response") else None)
    p=subprocess.run([binary,*mode],input=data,capture_output=True,timeout=5)
    if p.returncode:
        assert not p.stdout.strip(),(mode,p.stdout)
        return None
    return json.loads(p.stdout)
def without(x,*keys):return {k:v for k,v in x.items() if k not in keys}
def instant(s):
    m=re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:\.(\d{1,9}))?(Z|[+-]\d{2}:\d{2})",s,re.ASCII)
    assert m,s
    y,mo,d,h,mi,se=map(int,m.groups()[:6])
    ordinal=dt.date(y,mo,d).toordinal()-dt.date(1970,1,1).toordinal()
    zone=m[8]
    offset=0 if zone=="Z" else (1 if zone[0]=="+" else -1)*(int(zone[1:3])*3600+int(zone[4:6])*60)
    return dict(utc_seconds=ordinal*86400+h*3600+mi*60+se-offset,nanoseconds=int((m[7] or "").ljust(9,"0") or "0"))
times=["1970-01-01T00:00:00Z","1969-12-31T23:59:59.999999999Z","1970-01-01T01:30:00.123456789+01:30",
       "1970-01-01T00:00:00+00:00","0001-01-01T00:00:00+23:59","9999-12-31T23:59:59.999999999-23:59",
       "2026-01-01T00:00:00.1Z","2026-01-01T00:00:00.000000001Z"]
for year,month in itertools.product((1,4,100,400,1900,1969,1970,2000,2024,2026,9999),range(1,13)):
    last=calendar.monthrange(year,month)[1]
    times.extend([f"{year:04d}-{month:02d}-01T00:00:00Z",f"{year:04d}-{month:02d}-{last:02d}T23:59:59.123+01:30"])
rng=random.Random(140)
for i in range(96):
    y=rng.randint(1,9999);m=rng.randint(1,12);d=rng.randint(1,calendar.monthrange(y,m)[1])
    h=rng.randrange(24);mi=rng.randrange(60);se=rng.randrange(60);fraction=str(rng.randrange(10**9)).zfill(9)[:rng.randrange(1,10)]
    zone=rng.choice(("Z","+00:00","+05:45","-03:30","+23:59","-23:59"))
    times.append(f"{y:04d}-{m:02d}-{d:02d}T{h:02d}:{mi:02d}:{se:02d}.{fraction}{zone}")
for s in times:
    got=run("scheduled-event-instant",s);assert got==instant(s),(s,got,instant(s))
bad_times=["","2026-01-01","2026-01-01T00:00:00","0000-01-01T00:00:00Z","10000-01-01T00:00:00Z",
           "1900-02-29T00:00:00Z","2026-02-29T00:00:00Z","2026-04-31T00:00:00Z","2026-00-01T00:00:00Z",
           "2026-13-01T00:00:00Z","2026-01-00T00:00:00Z","2026-01-32T00:00:00Z","2026-01-01T24:00:00Z",
           "2026-01-01T00:60:00Z","2026-01-01T00:00:60Z","2026-01-01T00:00:00.Z","2026-01-01T00:00:00.1234567890Z",
           "2026-01-01T00:00:00+24:00","2026-01-01T00:00:00+00:60","2026-01-01T00:00:00-00:00",
           "2026-01-01T00:00:00+0100","2026-01-01T00:00:00+1:00","2026-1-01T00:00:00Z",
           "2026-01-01t00:00:00z","2026-01-01 00:00:00Z","2026-01-01T00:00:00Zx"," 2026-01-01T00:00:00Z",
           "2026-01-01T00:00:00Z\n","２０２６-01-01T00:00:00Z","2026-01-01T00:00:00.1"]
for s in bad_times:assert run("scheduled-event-instant",s) is None,s
valid_ids=["0","42","18446744073709551615","9223372036854775808"]
invalid_ids=["","00","01","+1","-1","1.0","1e1"," 1","1 ","1/2","1?2","1%2F","18446744073709551616","9"*21,"٤٢","42\n"]
req=0;bad=0
for ident in valid_ids:
    for q in ["none","true","false"]:
        suffix="" if q=="none" else "?with_user_count="+q
        assert run("scheduled-event-cores-request",ident,q)==dict(method="GET",path=f"/api/v10/guilds/{ident}/scheduled-events{suffix}")
        assert run("scheduled-event-core-request",ident,"43",q)==dict(method="GET",path=f"/api/v10/guilds/{ident}/scheduled-events/43{suffix}")
        assert run("scheduled-event-core-request","42",ident,q)==dict(method="GET",path=f"/api/v10/guilds/42/scheduled-events/{ident}{suffix}")
        req+=3
for ident in invalid_ids:
    assert run("scheduled-event-cores-request",ident,"none") is None
    assert run("scheduled-event-core-request",ident,"43","true") is None
    assert run("scheduled-event-core-request","42",ident,"false") is None
    bad+=3
optional=("description","creator_id","creator","image","user_count")
user_optional=("bot","system","banner","accent_color","avatar_decoration_data","collectibles")
def project(x):
    keys=(set(stage)-{"recurrence_rule","guild_scheduled_event_exceptions"})|set(optional)
    core={**{k:None for k in optional},**{k:v for k,v in x.items() if k in keys}}
    u=core["creator"]
    if u is not None:core["creator"]={**{k:None for k in user_optional},**u}
    if core["entity_metadata"] is not None:core["entity_metadata"]={"location":core["entity_metadata"]["location"]}
    return dict(event=core,present={**{k:k in x for k in ("creator_id","description","image")},"exceptions_empty_present":"guild_scheduled_event_exceptions" in x,"rsvp_null_present":"user_rsvp" in x},
                start=instant(x["scheduled_start_time"]),end=None if x["scheduled_end_time"] is None else instant(x["scheduled_end_time"]),
                creator_presence=None if u is None else {k:k in u for k in user_optional[2:]})
def collection(xs):return {"events":None if xs is None else [project(x) for x in xs]}
positive=[stage,external,voice,without(stage,"creator_id","description","image","guild_scheduled_event_exceptions"),dict(stage,user_rsvp=None),
          dict(stage,creator_id="47",creator=creator),dict(without(stage,"creator_id"),creator=creator),
          dict(stage,creator_id="47",creator=dict(creator,banner=None,accent_color=0)),
          dict(stage,id="18446744073709551615",user_count=2147483647,name="北"*100,description="Ä"*1000),
          dict(external,entity_metadata={"location":"Ä"*100,"future":True}),
          dict(external,scheduled_start_time="2026-12-28T00:00:00.000000001Z",scheduled_end_time="2026-12-28T01:00:00.000000002+01:00"),
          dict(stage,future=True)]
positive += [dict(stage,status=i) for i in range(1,5)]
for x in positive:
    got=run("scheduled-event-core-response",body=x);assert got==project(x),(got,x)
negative=[None,[],{}]
for key in set(stage)-{"creator_id","description","image","guild_scheduled_event_exceptions"}:negative.append(without(stage,key))
for k,vs in {"id":[None,42,"01","1/2","18446744073709551616"],"guild_id":[None,42,"01"],
             "name":[None,42,"","北"*101],"description":[True,42,"","Ä"*1001],"channel_id":[None,42,"01"],
             "creator_id":[42,"01"],"image":[False,42],"scheduled_start_time":[None,42,"2026-02-29T00:00:00Z"],
             "scheduled_end_time":[42,"2026-01-01T00:00:00Z","2026-12-28T00:00:00Z","2026-12-28T01:00:00+01:00"],
             "status":[None,True,0,5,"1"],"entity_type":[None,True,0,4,"1"],"entity_id":[42,"01"],
             "privacy_level":[None,True,0,1,3],"entity_metadata":[{},{"location":"fixture"},False],
             "recurrence_rule":[{},False,{"frequency":2}],"guild_scheduled_event_exceptions":[None,{},[{}]],"user_rsvp":[False,{}],
             "user_count":[None,True,-1,2147483648,1.5],"creator":[None,{},False,creator]}.items():
    negative.extend(dict(stage,**{k:v}) for v in vs)
negative.extend([dict(stage,creator_id="48",creator=creator),dict(stage,creator_id="47",creator=dict(creator,avatar=False)),
                 dict(external,channel_id="44"),dict(external,scheduled_end_time=None),dict(external,entity_metadata=None),
                 dict(external,entity_metadata={}),dict(external,entity_metadata={"location":None}),
                 dict(external,entity_metadata={"location":""}),dict(external,entity_metadata={"location":"北"*101}),
                 dict(voice,channel_id=None),dict(voice,entity_metadata={})])
for x in negative:assert run("scheduled-event-core-response",body=x) is None,x
lpos=[None,[],[stage,external,voice],[dict(stage,id=str(i)) for i in range(128)]]
lneg=[{},[None],[stage,stage],[dict(stage,guild_id="44")],[stage,{}],[dict(stage,id=str(i)) for i in range(129)],
      [stage,dict(external,recurrence_rule={})]]
for x in lpos:assert run("scheduled-event-cores-response","42",body=x)==collection(x)
for x in lneg:assert run("scheduled-event-cores-response","42",body=x) is None,x
assert run("scheduled-event-cores-response","04",body=[]) is None
wire=json.dumps(stage,separators=(",",":"),ensure_ascii=False)
raw_cases=[wire[:-1],wire.replace('"id":"43"','"id":"43","id":"44"'),wire.replace('"Fixture event"','"\\ud800"'),
           wire.replace('"Fixture event"','"'+("x"*65536)+'"'),
           wire.replace('"entity_metadata":null','"entity_metadata":null,"future":{"k":1,"k":2}'),
           wire.replace('"status":1','"status":1,"status":2')]
for x in raw_cases:assert run("scheduled-event-core-response",raw=x.encode()) is None
def outcome(kind,code=0,response=None):return dict(kind=kind,code=code,retry_after_ms=0,**{"global":False},response=response)
cases=[
(("scheduled-event-cores-demo","42","true"),outcome("ok",response=collection([stage,external]))),
(("scheduled-event-cores-demo","42","false"),outcome("ok",response=collection([stage,external]))),
(("scheduled-event-cores-demo","43","none"),outcome("malformed")),
(("scheduled-event-cores-demo","44","none"),outcome("ok",response=collection(None))),
(("scheduled-event-cores-demo","04","none"),outcome("invalid_id")),
(("scheduled-event-core-demo","42","43","true"),outcome("ok",response=project(stage))),
(("scheduled-event-core-demo","42","43","false"),outcome("ok",response=project(stage))),
(("scheduled-event-core-demo","42","44","none"),outcome("malformed")),
(("scheduled-event-core-demo","43","43","none"),outcome("malformed")),
(("scheduled-event-core-demo","42","45","none"),outcome("ok",response=project(external))),
(("scheduled-event-core-demo","42","47","none"),outcome("stop",50001)),
(("scheduled-event-core-demo","42","04","none"),outcome("invalid_id"))]
for args,want in cases:assert run(*args)==want,args
print(f"Scheduled Event instant independent oracle: {len(times)}/{len(times)} exact, {len(bad_times)}/{len(bad_times)} invalid")
print(f"Scheduled Event independent requests: {req}/{req} exact, {bad}/{bad} invalid")
print(f"Scheduled Event core response: {len(positive)}/{len(positive)} exact, {len(negative)}/{len(negative)} invalid")
print(f"Scheduled Event nullable list: {len(lpos)}/{len(lpos)} exact, {len(lneg)+1}/{len(lneg)+1} invalid")
print(f"Scheduled Event raw controls: {len(raw_cases)}/{len(raw_cases)}; synthetic facades: {len(cases)}/{len(cases)} exact")
