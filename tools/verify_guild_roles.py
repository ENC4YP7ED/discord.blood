"""Independent synthetic native-process oracle for role response metadata."""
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
base=dict(id="43",name="fixture",permissions="0",position=0,color=0,colors=dict(primary_color=0,secondary_color=None,tertiary_color=None),hoist=False,managed=False,mentionable=False,icon=None,unicode_emoji=None,flags=0)
flag_keys=("premium_subscriber","available_for_purchase","guild_connections")
tag_ids=("bot_id","integration_id","subscription_listing_id")
def project(obj):
    out=dict(obj)
    tags=obj.get("tags")
    out["tags"]=None if tags is None else {k:tags.get(k) for k in tag_ids}
    return {"role":out,"tag_presence":{k:tags is not None and k in tags for k in flag_keys}}
pos=[base,dict(base,tags={}),dict(base,tags={k:None for k in flag_keys}),dict(base,tags={k:"18446744073709551615" for k in tag_ids}),dict(base,permissions="1234567890123456789012345678901234567890"),dict(base,position=-2147483648,flags=2147483647)]
for obj in pos: assert decode("guild-role-response",obj)==project(obj)
for i in [-2147483648,2147483647]:
    x=dict(base,colors=dict(primary_color=i,secondary_color=i,tertiary_color=i))
    assert decode("guild-role-response",x)==project(x)
    pos.append(x)
lst=[dict(obj,id=str(i)) for i,obj in enumerate(pos)]
def list_project(items):
    values=[project(x) for x in items]
    return {"roles":[x["role"] for x in values],"tag_presence":[x["tag_presence"] for x in values]}
for items in ([],lst):assert decode("guild-roles-response",items)==list_project(items)
negative=[{},[],None]
for k in base:
    bad=dict(base);del bad[k];negative.append(bad)
for k,vs in {"id":[None,42,"01","18446744073709551616"],"permissions":[None,42,"","-1","1.0","x"],"name":[None,42],"managed":[1,None],"hoist":[0],"mentionable":["true"],"flags":[2147483648,-2147483649,True,1.0],"position":[2147483648],"icon":[False],"unicode_emoji":[0],"tags":[None,False,{"bot_id":None},{"bot_id":"01"},{"premium_subscriber":True},{"available_for_purchase":0},{"guild_connections":False}],"colors":[None,{},{"primary_color":None,"secondary_color":None,"tertiary_color":None},{"primary_color":0,"secondary_color":2147483648,"tertiary_color":None}]}.items():negative.extend(dict(base,**{k:v}) for v in vs)
for obj in negative: assert decode("guild-role-response",obj) is None,obj
for obj in (None,{},[base,base],[base,{}]): assert decode("guild-roles-response",obj) is None
for sid in ("0","42","18446744073709551615"):
    assert run("guild-roles-request",sid)=={"method":"GET","path":f"/api/v10/guilds/{sid}/roles"}
    assert run("guild-role-request",sid,"43")=={"method":"GET","path":f"/api/v10/guilds/{sid}/roles/43"}
bad=("","01","-1","42/3","42?x=2","18446744073709551616")
for sid in bad:
    assert run("guild-roles-request",sid) is None
    assert run("guild-role-request",sid,"43") is None
    assert run("guild-role-request","42",sid) is None
wire=json.dumps(base,separators=(',',':'))
raw=[wire.replace('"id":"43"','"id":"43","id":"44"'),wire.replace('"primary_color":0','"primary_color":0,"primary_color":1'),wire[:-1]+',"tags":{"premium_subscriber":null,"premium_subscriber":null}}',wire[:-1],wire.replace('"fixture"','"\\ud800"'),wire.replace('"fixture"','"'+"x"*65536+'"')]
for b in raw:assert run("guild-role-response",wire=b,allow_error=True) is None
mock=dict(base,tags={"premium_subscriber":None})
common={"kind":"ok","code":0,"retry_after_ms":0,"global":False}
assert run("guild-role-demo")==dict(common,response=project(mock))
assert run("guild-roles-demo")==dict(common,response=list_project([mock]))
print(f"Role responses {len(pos)}/{len(pos)} exact; {len(negative)}/{len(negative)} invalid; lists 2/2 exact 4/4 invalid")
print("Request 6/6 exact, 18/18 refused; raw 6/6; synthetic facade 2/2")
