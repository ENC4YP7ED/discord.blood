"""Synthetic widget display-snapshot oracle. No real guild lookups or links opened."""
from pathlib import Path
import json,subprocess,sys
binary=str(Path(sys.argv[1]).resolve())
member=dict(id="fixture-local-label",username="synthetic",discriminator="0000",avatar=None,status="online",avatar_url="https://widget.invalid/avatar/fixture")
channel=dict(id="43",name="fixture channel",position=1)
base=dict(id="42",name="Fixture Guild",instant_invite=None,channels=[channel],members=[member],presence_count=1)
optional=("activity","deaf","mute","self_deaf","self_mute","suppress","channel_id")
def run(*mode,body=None,raw=None):
    data=raw if raw is not None else (json.dumps(body,ensure_ascii=False,allow_nan=False).encode() if mode[0].endswith("-response") else None)
    p=subprocess.run([binary,*mode],input=data,capture_output=True,timeout=5)
    if p.returncode:
        assert not p.stdout.strip(),(mode,p.stdout)
        return None
    return json.loads(p.stdout)
valid_ids=["0","42","18446744073709551615","9223372036854775808"]
invalid_ids=["","00","01","+1","-1","1.0","1e1"," 1","1 ","1/2","1?2","1%2F","18446744073709551616","9"*21,"٤٢","42\n"]
for ident in valid_ids:
    assert run("guild-widget-json-request",ident)==dict(method="GET",path=f"/api/v10/guilds/{ident}/widget.json")
for ident in invalid_ids:assert run("guild-widget-json-request",ident) is None
def project(x):
    channels=[{k:v for k,v in c.items() if k in channel} for c in x["channels"]]
    members=[]
    for m in x["members"]:
        out={**{k:None for k in optional},**{k:v for k,v in m.items() if k in set(member)|set(optional)}}
        if out["activity"] is not None:out["activity"]={"name":out["activity"]["name"]}
        members.append(out)
    return {**{k:v for k,v in x.items() if k in base},"channels":channels,"members":members}
valid=[base,dict(base,channels=[],members=[],presence_count=0),dict(base,id="18446744073709551615",name="Ä北"),dict(base,name="北"*100),
       dict(base,instant_invite="https://fixture.invalid/invite/example"),dict(base,presence_count=2147483647),
       dict(base,channels=[dict(channel,position=-2147483648)]),dict(base,channels=[dict(channel,id=str(i)) for i in range(128)]),
       dict(base,members=[dict(member,id=str(i)) for i in range(100)],presence_count=100),
       dict(base,members=[member,dict(member,username="another display row",id=member["id"])],presence_count=2),
       dict(base,members=[dict(member,id="0")]),dict(base,members=[dict(member,id="placeholder",activity={"name":"fixture"},deaf=True,mute=False,self_deaf=False,self_mute=True,suppress=False,channel_id="43")]),
       dict(base,members=[dict(member,avatar_url="https://widget.invalid/a%20b?x=1#data",activity={"name":"fixture","future":1})]),
       dict(base,members=[dict(member,status="idle",future=1)]),dict(base,future=1)]
for body in valid:
    got=run("guild-widget-json-response",body=body);assert got==project(body),(got,body)
negative=[None,[],{}]
for key in base:
    x=dict(base);x.pop(key);negative.append(x)
for k,vs in {"id":[None,42,"01","1/2","18446744073709551616"],"name":[None,42,"","Ä","x"*101,"北"*101],
             "instant_invite":[False,42],"channels":[None,{},[None],[channel,channel],[dict(channel,id=str(i)) for i in range(129)]],
             "members":[None,{},[None],[dict(member,id=str(i)) for i in range(101)]],
             "presence_count":[None,True,-1,2147483648,1.5,"1"]}.items():
    negative.extend(dict(base,**{k:v}) for v in vs)
for key in channel:
    x=dict(channel);x.pop(key);negative.append(dict(base,channels=[x]))
for k,vs in {"id":[None,42,"01","18446744073709551616"],"name":[None,42],"position":[True,None,2147483648,-2147483649,0.5]}.items():
    negative.extend(dict(base,channels=[dict(channel,**{k:v})]) for v in vs)
for key in member:
    x=dict(member);x.pop(key);negative.append(dict(base,members=[x]))
for k,vs in {"id":[None,42],"username":[None,42],"discriminator":[None,0,"0","1234"],"avatar":[False,"fixture"],
             "status":[None,42],"avatar_url":[None,42,"http://widget.invalid/a","https://","https:///a","https://user@widget.invalid/a",
             "https://-widget.invalid/a","https://widget-.invalid/a","https://widget..invalid/a","https://widget.invalid/a b",
             "https://widget.invalid/%ZZ","https://widget.invalid/%","https://widget.invalid/\\a"],
             "activity":[None,False,{},{"name":None}],"channel_id":[None,42,"01"],
             "deaf":[None,1],"mute":[None,"true"],"self_deaf":[0],"self_mute":[None],"suppress":[{}]}.items():
    negative.extend(dict(base,members=[dict(member,**{k:v})]) for v in vs)
for body in negative:assert run("guild-widget-json-response",body=body) is None,body
wire=json.dumps(base,separators=(",",":"),ensure_ascii=False)
raw_cases=[wire.replace('"id":"42"','"id":"42","id":"44"'),wire[:-1],
           wire.replace('"synthetic"','"\\ud800"'),wire.replace('"synthetic"','"'+("x"*65536)+'"'),
           wire.replace('"username":"synthetic"','"username":"synthetic","username":"other"'),
           wire.replace('"presence_count":1','"presence_count":1,"future":{"k":1,"k":2}')]
for raw in raw_cases:assert run("guild-widget-json-response",raw=raw.encode()) is None
def outcome(kind,code=0,response=None):return dict(kind=kind,code=code,retry_after_ms=0,**{"global":False},response=response)
assert run("guild-widget-json-demo","42")==outcome("ok",response=project(base))
assert run("guild-widget-json-demo","43")==outcome("malformed")
assert run("guild-widget-json-demo","44")==outcome("malformed")
assert run("guild-widget-json-demo","45")==outcome("stop",50001)
assert run("guild-widget-json-demo","04")==outcome("invalid_id")
print(f"Guild Widget independent requests: {len(valid_ids)}/{len(valid_ids)} exact, {len(invalid_ids)}/{len(invalid_ids)} invalid")
print(f"Guild Widget display-snapshot response: {len(valid)}/{len(valid)} exact, {len(negative)}/{len(negative)} invalid")
print(f"Guild Widget raw controls: {len(raw_cases)}/{len(raw_cases)}; synthetic facades: 5/5 exact")
