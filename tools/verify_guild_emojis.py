"""Independent authored, non-network native-process oracle for emoji metadata."""
import argparse, json, subprocess
p=argparse.ArgumentParser()
p.add_argument('--binary',required=True)
a=p.parse_args()
def run(*mode,wire="",allow_error=False):
    r=subprocess.run([a.binary,*mode],input=wire,text=True,capture_output=True,timeout=3)
    if r.returncode:
        assert allow_error and not r.stdout.strip(), r.stderr
        return None
    return json.loads(r.stdout)
def decode(mode,obj):
    return run(mode,wire=json.dumps(obj))
base=dict(id="43",name="fixture",roles=["44"],require_colons=True,managed=False,animated=False,available=True)
user=dict(id="42",username="fixture",avatar=None,discriminator="0",flags=0,public_flags=0,global_name=None,primary_guild=None)
optional=("bot","system","banner","accent_color","avatar_decoration_data","collectibles")
def project(obj):
    out=dict(obj)
    u=out.get("user")
    out["user"]=None if u is None else {**{k:None for k in optional},**u}
    return {"emoji":out,"user_presence":None if u is None else {k:k in u for k in optional[2:]}}
pos=[base,dict(base,roles=[]),dict(base,id="18446744073709551615",roles=["0","18446744073709551615"],animated=True),dict(base,user=user),dict(base,user=dict(user,banner=None,accent_color=0,avatar_decoration_data={"asset":"a","sku_id":"1"},collectibles={"nameplate":None})),dict(base,user=dict(user,global_name="fixture",primary_guild=dict(identity_guild_id="44",identity_enabled=True,tag="AB",badge=None)))]
for obj in pos: assert decode("guild-emoji-response",obj)==project(obj)
def list_project(items):
    values=[project(x) for x in items] if items is not None else []
    return {"emojis":None if items is None else [x["emoji"] for x in values],"user_presence":[x["user_presence"] for x in values]}
lst=[dict(obj,id=str(i)) for i,obj in enumerate(pos)]
for items in (None,[],lst):assert decode("guild-emojis-response",items)==list_project(items)
negative=[{},[],None]
for k in base:
    bad=dict(base);del bad[k];negative.append(bad)
for k,vs in {"id":[None,42,"01","18446744073709551616"],"name":[None,42],"managed":[1,None],"require_colons":[0],"animated":["true"],"available":[None],"roles":[None,False,[42],["01"],["44","44"],["18446744073709551616"]],"user":[None,False,{},dict(user,id=42),dict(user,avatar=False),dict(user,bot=None),dict(user,flags=9007199254740992),dict(user,primary_guild={}),dict(user,collectibles={"nameplate":{}})]}.items():
    negative.extend(dict(base,**{k:v}) for v in vs)
for obj in negative: assert decode("guild-emoji-response",obj) is None,obj
for obj in ({},[base,base],[base,{}],[base]*129): assert decode("guild-emojis-response",obj) is None
for sid in ("0","42","18446744073709551615"):
    assert run("guild-emojis-request",sid)=={"method":"GET","path":f"/api/v10/guilds/{sid}/emojis"}
    assert run("guild-emoji-request",sid,"43")=={"method":"GET","path":f"/api/v10/guilds/{sid}/emojis/43"}
bad=("","01","-1","42/3","42?x=2","18446744073709551616")
for sid in bad:
    assert run("guild-emojis-request",sid) is None
    assert run("guild-emoji-request",sid,"43") is None
    assert run("guild-emoji-request","42",sid) is None
wire=json.dumps(base,separators=(',',':'))
nested=json.dumps(dict(base,user=user),separators=(',',':'))
raw=[wire.replace('"id":"43"','"id":"43","id":"44"'),nested.replace('"username":"fixture"','"username":"fixture","username":"other"'),wire[:-1],wire.replace('"fixture"','"\\ud800"'),wire.replace('"fixture"','"'+"x"*65536+'"')]
for b in raw:assert run("guild-emoji-response",wire=b,allow_error=True) is None
common={"kind":"ok","code":0,"retry_after_ms":0,"global":False}
assert run("guild-emoji-demo")==dict(common,response=project(base))
assert run("guild-emojis-demo")==dict(common,response=list_project([base]))
print(f"Emoji responses {len(pos)}/{len(pos)} exact; {len(negative)}/{len(negative)} invalid; lists 3/3 exact 4/4 invalid")
print("Request 6/6 exact, 18/18 refused; raw 5/5; synthetic facade 2/2")
