"""Independent authored fixture oracle for the three read-only sticker metadata routes."""
import argparse,json,subprocess
p=argparse.ArgumentParser()
p.add_argument('--binary',required=True)
a=p.parse_args()
def run(*mode,wire="",allow_error=False):
    r=subprocess.run([a.binary,*mode],input=wire,text=True,capture_output=True,timeout=3)
    if r.returncode:
        assert allow_error and not r.stdout.strip(), r.stderr
        return None
    return json.loads(r.stdout)
def decode(mode,obj):return run(mode,wire=json.dumps(obj))
base=dict(id="43",name="fixture",tags="fixture",type=2,format_type=None,description=None,available=True,guild_id="42")
standard=dict(id="44",name="fixture",tags="fixture",type=1,format_type=1,description=None,pack_id="45",sort_value=0)
user=dict(id="42",username="fixture",avatar=None,discriminator="0",flags=0,public_flags=0,global_name=None,primary_guild=None)
optional=("bot","system","banner","accent_color","avatar_decoration_data","collectibles")
def project(obj):
    out=dict(obj);u=out.get("user")
    out["user"]=None if u is None else {**{k:None for k in optional},**u}
    return {"sticker":out,"user_presence":None if u is None else {k:k in u for k in optional[2:]}}
def list_project(items):
    values=[project(x) for x in items]
    return {"stickers":[x["sticker"] for x in values],"user_presence":[x["user_presence"] for x in values]}
good=[base,*[dict(base,format_type=i) for i in range(1,5)],dict(base,user=user),dict(base,user=dict(user,banner=None,accent_color=0,avatar_decoration_data={"asset":"a","sku_id":"1"},collectibles={"nameplate":None})),dict(base,id="18446744073709551615",description="fixture",available=False)]
for obj in good:
    assert decode("guild-sticker-response",obj)==project(obj)
    assert decode("sticker-response",obj)=={"standard":None,"guild":project(obj)}
standards=[dict(standard,format_type=i) for i in (None,1,2,3,4)]+[dict(standard,sort_value=i) for i in (-2147483648,2147483647)]
for obj in standards:assert decode("sticker-response",obj)=={"standard":obj,"guild":None}
lst=[dict(obj,id=str(i)) for i,obj in enumerate(good)]
for items in ([],lst):assert decode("guild-stickers-response",items)==list_project(items)
negative=[{},[],None]
for k in base:
    bad=dict(base);del bad[k];negative.append(bad)
for k,vs in {"id":[None,42,"01","18446744073709551616"],"guild_id":[None,42,"01"],"name":[None,42],"tags":[None,42],"type":[1,3,2.0,True],"format_type":[0,5,False,1.0],"description":[0],"available":[None,1],"user":[None,False,{},dict(user,id=42),dict(user,avatar=False),dict(user,bot=None),dict(user,flags=9007199254740992)]}.items():
    negative.extend(dict(base,**{k:v}) for v in vs)
for obj in negative:
    assert decode("guild-sticker-response",obj) is None,obj
    assert decode("sticker-response",obj) is None,obj
badstd=[dict(standard,type=2),dict(standard,type=1.0),dict(standard,sort_value=2147483648),dict(standard,pack_id="01"),dict(standard,format_type=5)]
for k in standard:
    obj=dict(standard);del obj[k];badstd.append(obj)
for obj in badstd:assert decode("sticker-response",obj) is None
for obj in (None,{},[base,base],[base,{}],[dict(base,guild_id="46")],[base]*129):assert decode("guild-stickers-response",obj) is None
for sid in ("0","42","18446744073709551615"):
    assert run("guild-stickers-request",sid)=={"method":"GET","path":f"/api/v10/guilds/{sid}/stickers"}
    assert run("guild-sticker-request",sid,"43")=={"method":"GET","path":f"/api/v10/guilds/{sid}/stickers/43"}
    assert run("sticker-request",sid)=={"method":"GET","path":f"/api/v10/stickers/{sid}"}
for sid in ("","01","-1","42/3","42?x=2","18446744073709551616"):
    assert run("guild-stickers-request",sid) is None
    assert run("guild-sticker-request",sid,"43") is None
    assert run("guild-sticker-request","42",sid) is None
    assert run("sticker-request",sid) is None
wire=json.dumps(base,separators=(',',':'))
nested=json.dumps(dict(base,user=user),separators=(',',':'))
raw=[wire.replace('"type":2','"type":2,"type":1'),nested.replace('"username":"fixture"','"username":"fixture","username":"other"'),wire[:-1],wire.replace('"fixture"','"\\ud800"'),wire.replace('"fixture"','"'+"x"*65536+'"')]
for b in raw:assert run("sticker-response",wire=b,allow_error=True) is None
common={"kind":"ok","code":0,"retry_after_ms":0,"global":False}
assert run("guild-sticker-demo")==dict(common,response=project(base))
assert run("guild-stickers-demo")==dict(common,response=list_project([base]))
assert run("sticker-demo")==dict(common,response={"standard":standard,"guild":None})
print(f"Guild sticker {len(good)}/{len(good)} exact; generic variants {len(good)+len(standards)}/{len(good)+len(standards)} exact; guild/generic each {len(negative)}/{len(negative)} invalid; generic standard {len(badstd)}/{len(badstd)} invalid")
print("Lists 2/2 exact 6/6 invalid; routes 9/9 exact 24/24 refused; raw 5/5; synthetic facade 3/3")
