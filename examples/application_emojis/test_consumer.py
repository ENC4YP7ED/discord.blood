"""Independent native oracle for application emoji metadata; no assets or network."""
from pathlib import Path
import itertools,json,subprocess,sys
binary=str(Path(sys.argv[1]).resolve())
base=dict(id="43",name="fixture",roles=[],require_colons=True,managed=False,animated=False,available=True)
user=dict(id="42",username="fixture",avatar=None,discriminator="0",flags=0,public_flags=0,global_name=None,primary_guild=None)
optional=("bot","system","banner","accent_color","avatar_decoration_data","collectibles")
def run(*mode,body=None,raw=None):
    data=raw if raw is not None else (json.dumps(body,ensure_ascii=False).encode() if mode[0].endswith("-response") else None)
    p=subprocess.run([binary,*mode],input=data,capture_output=True,timeout=5)
    if p.returncode:
        assert not p.stdout.strip(),(mode,p.stdout)
        return None
    return json.loads(p.stdout)
valid_ids=["0","42","18446744073709551615","9223372036854775808"]
invalid_ids=["","00","01","+1","-1","1.0","1e1"," 1","1 ","1/2","1?2","1%2F","18446744073709551616","9"*21,"٤٢","42\n"]
for ident in valid_ids:
    assert run("app-emojis-request",ident)==dict(method="GET",path=f"/api/v10/applications/{ident}/emojis")
    assert run("app-emoji-request",ident,"43")==dict(method="GET",path=f"/api/v10/applications/{ident}/emojis/43")
    assert run("app-emoji-request","42",ident)==dict(method="GET",path=f"/api/v10/applications/42/emojis/{ident}")
for ident in invalid_ids:
    assert run("app-emojis-request",ident) is None
    assert run("app-emoji-request",ident,"43") is None
    assert run("app-emoji-request","42",ident) is None

def project(x):
    out={k:v for k,v in x.items() if k in set(base)|{"user"}}
    u=out.get("user")
    out["user"]=None if u is None else {**{k:None for k in optional},**u}
    return {"emoji":out,"user_presence":None if u is None else {k:k in u for k in optional[2:]}}
def collection(xs):
    vals=[project(x) for x in xs]
    return {"items":[x["emoji"] for x in vals],"user_presence":[x["user_presence"] for x in vals]}
positive=[base,{**base,"name":"Fiktion Ä北","roles":["0","18446744073709551615"]},
          {**base,"user":user},{**base,"user":{**user,"banner":None,"accent_color":0}},
          {**base,"user":{**user,"collectibles":{"nameplate":None}}},{**base,"future":True}]
for flags in itertools.product((False,True),repeat=4):
    positive.append(dict(base,**dict(zip(("require_colons","managed","animated","available"),flags))))
for x in positive:assert run("app-emoji-response",body=x)==project(x)
lpos=[[],[base],[{**x,"id":str(i)} for i,x in enumerate(positive)],
      [{**base,"id":str(i)} for i in range(128)]]
for x in lpos:assert run("app-emojis-response",body={"items":x})==collection(x)
negative=[{},[],None]
for k in base:
    x=dict(base);x.pop(k);negative.append(x)
for k,vs in {"id":[None,42,"01","18446744073709551616"],"name":[None,42],
             "managed":[1,None],"require_colons":[0],"animated":["true"],"available":[None],
             "roles":[None,False,[42],["01"],["44","44"],["18446744073709551616"]],
             "user":[None,False,{},dict(user,id=42),dict(user,avatar=False),dict(user,bot=None),
                     dict(user,flags=9007199254740992),dict(user,primary_guild={}),dict(user,collectibles={"nameplate":{}})]}.items():
    negative.extend(dict(base,**{k:v}) for v in vs)
for x in negative:assert run("app-emoji-response",body=x) is None,x
lneg=[{},[],None,{"items":None},{"items":{}},{"items":[None]},{"items":[base,base]},
      {"items":[base,{}]},{"items":[{**base,"id":str(i)} for i in range(129)]}]
for x in lneg:assert run("app-emojis-response",body=x) is None,x
wire=json.dumps(base,separators=(",",":"))
nested=json.dumps({"items":[{**base,"user":user}]},separators=(",",":"))
raw_cases=[
("app-emoji-response",wire.replace('"id":"43"','"id":"43","id":"44"')),
("app-emoji-response",wire[:-1]),("app-emoji-response",wire.replace('"fixture"','"\\ud800"')),
("app-emoji-response",wire.replace('"fixture"','"'+("x"*65536)+'"')),
("app-emojis-response",'{"items":[],"items":[]}'),
("app-emojis-response",nested.replace('"username":"fixture"','"username":"fixture","username":"other"')),
("app-emojis-response",'{"items":[],"future":{"k":1,"k":2}}')]
for mode,x in raw_cases:assert run(mode,raw=x.encode()) is None
def out(kind,code=0,response=None):
    return dict(kind=kind,code=code,retry_after_ms=0,**{"global":False},response=response)
assert run("app-emojis-demo","42")==out("ok",response=collection([base]))
assert run("app-emojis-demo","43")==out("malformed")
assert run("app-emojis-demo","45")==out("stop",50001)
assert run("app-emojis-demo","04")==out("invalid_id")
assert run("app-emoji-demo","42","43")==out("ok",response=project(base))
assert run("app-emoji-demo","42","44")==out("malformed")
assert run("app-emoji-demo","42","45")==out("malformed")
assert run("app-emoji-demo","42","46")==out("stop",50001)
assert run("app-emoji-demo","42","04")==out("invalid_id")
print(f"Application Emoji independent requests: {3*len(valid_ids)}/{3*len(valid_ids)} exact, {3*len(invalid_ids)}/{3*len(invalid_ids)} invalid")
print(f"Application Emoji independent single response: {len(positive)}/{len(positive)} exact, {len(negative)}/{len(negative)} invalid")
print(f"Application Emoji list wrapper: {len(lpos)}/{len(lpos)} exact, {len(lneg)}/{len(lneg)} invalid")
print(f"Application Emoji raw controls: {len(raw_cases)}/{len(raw_cases)}; synthetic facades: 9/9 exact")
