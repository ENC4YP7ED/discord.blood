"""Independent offline soundboard metadata oracle. No audio or network."""
from pathlib import Path
import copy,json,subprocess,sys
binary=str(Path(sys.argv[1]).resolve())
base=dict(name="fixture",sound_id="43",volume=0.5,emoji_id=None,emoji_name="♪",available=True)
guild=dict(base,guild_id="42",emoji_id="1",emoji_name=None)
user=dict(id="42",username="fixture",avatar=None,discriminator="0",flags=0,public_flags=0,global_name=None,primary_guild=None)
optional=("bot","system","banner","accent_color","avatar_decoration_data","collectibles")
def run(*mode,body=None,raw=None):
    data=raw if raw is not None else (json.dumps(body,ensure_ascii=False,allow_nan=False).encode() if mode[0].endswith("-response") else None)
    p=subprocess.run([binary,*mode],input=data,capture_output=True,timeout=5)
    if p.returncode:
        assert not p.stdout.strip(),(mode,p.stdout)
        return None
    return json.loads(p.stdout)
valid_ids=["0","42","18446744073709551615","9223372036854775808"]
invalid_ids=["","00","01","+1","-1","1.0","1e1"," 1","1 ","1/2","1?2","1%2F","18446744073709551616","9"*21,"٤٢","42\n"]
assert run("soundboard-default-request")==dict(method="GET",path="/api/v10/soundboard-default-sounds")
for ident in valid_ids:
    assert run("soundboard-guild-request",ident)==dict(method="GET",path=f"/api/v10/guilds/{ident}/soundboard-sounds")
    assert run("soundboard-sound-request",ident,"43")==dict(method="GET",path=f"/api/v10/guilds/{ident}/soundboard-sounds/43")
    assert run("soundboard-sound-request","42",ident)==dict(method="GET",path=f"/api/v10/guilds/42/soundboard-sounds/{ident}")
for ident in invalid_ids:
    assert run("soundboard-guild-request",ident) is None
    assert run("soundboard-sound-request",ident,"43") is None
    assert run("soundboard-sound-request","42",ident) is None
def project(x):
    out={k:v for k,v in x.items() if k in set(base)|{"user","guild_id"}}
    out.setdefault("guild_id",None)
    u=out.get("user")
    out["user"]=None if u is None else {**{k:None for k in optional},**u}
    return {"sound":out,"user_presence":None if u is None else {k:k in u for k in optional[2:]}}
def collection(xs):
    vals=[project(x) for x in xs]
    return {"items":[x["sound"] for x in vals],"user_presence":[x["user_presence"] for x in vals]}
positive=[base,guild,dict(base,available=False),dict(base,name="Fiktion Ä北",emoji_name="🦆"),dict(base,emoji_name=None),
          dict(base,emoji_id="18446744073709551615",emoji_name=None),
          dict(guild,user=user),dict(guild,user=dict(user,banner=None,accent_color=0)),
          dict(guild,user=dict(user,collectibles={"nameplate":None})),dict(base,future=True)]
positive += [dict(base,volume=v) for v in (0,1,0.0,1.0,0.125,0.3333333333333,0.9999999999999999,1e-10)]
for x in positive:
    got=run("soundboard-sound-response",body=x)
    want=project(x)
    assert got==want,(got,want)
dpos=[[],[base],[dict(base,sound_id=str(i)) for i in range(128)],[dict(base,user=user)]]
gpos=[[],[guild],[dict(guild,sound_id=str(i)) for i in range(128)],[dict(guild,sound_id="43"),dict(base,sound_id="44")],[dict(guild,user=user)]]
for x in dpos: assert run("soundboard-default-response",body=x)==collection(x)
for x in gpos: assert run("soundboard-guild-response","42",body={"items":x})==collection(x)
negative=[{},[],None]
for k in base:
    x=dict(base);x.pop(k);negative.append(x)
for k,vs in {"name":[None,42],"sound_id":[None,42,"01","18446744073709551616"],
             "volume":[None,True,"0.5",[],{},-0.1,1.01,2],"emoji_id":[-1,"01","1/2"],
             "emoji_name":[True,42],"guild_id":[None,42,"01"],"available":[None,"true",1],
             "user":[None,False,{},dict(user,id=42),dict(user,avatar=False),dict(user,bot=None),
                     dict(user,flags=9007199254740992),dict(user,primary_guild={}),dict(user,collectibles={"nameplate":{}})]}.items():
    negative.extend(dict(base,**{k:v}) for v in vs)
for x in negative: assert run("soundboard-sound-response",body=x) is None,x
dneg=[{},None,{"items":[]},[None],[base,base],[guild],[base,{}],[dict(base,sound_id=str(i)) for i in range(129)]]
gneg=[{},[],None,{"items":None},{"items":{}},{"items":[None]},{"items":[base,base]},
      {"items":[dict(guild,guild_id="44")]},{"items":[base,{}]},{"items":[dict(base,sound_id=str(i)) for i in range(129)]}]
for x in dneg: assert run("soundboard-default-response",body=x) is None,x
for x in gneg: assert run("soundboard-guild-response","42",body=x) is None,x
assert run("soundboard-guild-response","04",body={"items":[]}) is None
wire=json.dumps(base,separators=(",",":"),ensure_ascii=False)
nested=json.dumps({"items":[dict(guild,user=user)]},separators=(",",":"))
raw_cases=[
(("soundboard-sound-response",),wire.replace('"sound_id":"43"','"sound_id":"43","sound_id":"44"')),
(("soundboard-sound-response",),wire[:-1]),(("soundboard-sound-response",),wire.replace('"fixture"','"\\ud800"')),
(("soundboard-sound-response",),wire.replace('"fixture"','"'+("x"*65536)+'"')),
(("soundboard-sound-response",),wire.replace('0.5','1e309')),
(("soundboard-guild-response","42"),'{"items":[],"items":[]}'),
(("soundboard-guild-response","42"),nested.replace('"username":"fixture"','"username":"fixture","username":"other"')),
(("soundboard-default-response",),'[{"future":{"k":1,"k":2}}]')]
for mode,x in raw_cases: assert run(*mode,raw=x.encode()) is None
def out(kind,code=0,response=None):return dict(kind=kind,code=code,retry_after_ms=0,**{"global":False},response=response)
assert run("soundboard-default-demo")==out("ok",response=collection([base]))
assert run("soundboard-guild-demo","42")==out("ok",response=collection([guild]))
assert run("soundboard-guild-demo","43")==out("malformed")
assert run("soundboard-guild-demo","44")==out("malformed")
assert run("soundboard-guild-demo","45")==out("stop",50001)
assert run("soundboard-guild-demo","04")==out("invalid_id")
assert run("soundboard-sound-demo","42","43")==out("ok",response=project(guild))
assert run("soundboard-sound-demo","42","44")==out("malformed")
assert run("soundboard-sound-demo","44","43")==out("malformed")
assert run("soundboard-sound-demo","42","45")==out("ok",response=project(dict(base,sound_id="45",volume=1,emoji_name=None)))
assert run("soundboard-sound-demo","42","46")==out("malformed")
assert run("soundboard-sound-demo","42","47")==out("stop",50001)
assert run("soundboard-sound-demo","42","04")==out("invalid_id")
print(f"Soundboard metadata independent requests: {1+3*len(valid_ids)}/{1+3*len(valid_ids)} exact, {3*len(invalid_ids)}/{3*len(invalid_ids)} invalid")
print(f"Soundboard single response: {len(positive)}/{len(positive)} exact, {len(negative)}/{len(negative)} invalid")
print(f"Soundboard default array: {len(dpos)}/{len(dpos)} exact, {len(dneg)}/{len(dneg)} invalid")
print(f"Soundboard guild wrapper: {len(gpos)}/{len(gpos)} exact, {len(gneg)+1}/{len(gneg)+1} invalid")
print(f"Soundboard raw controls: {len(raw_cases)}/{len(raw_cases)}; synthetic facades: 13/13 exact")
