"""Synthetic read-only application command core projection oracle. No execution or network."""
from pathlib import Path
import json,subprocess,sys
binary=str(Path(sys.argv[1]).resolve())
base=dict(id="43",application_id="42",version="1",default_member_permissions=None,type=1,name="fixture",description="Synthetic command",options=[])
guild=dict(base,guild_id="44")
optional=("name_localized","name_localizations","description_localized","description_localizations","guild_id","dm_permission","default_permission","contexts","integration_types","nsfw","handler")
presence=("name_localizations","description_localizations","default_permission","contexts")
def run(*mode,body=None,raw=None):
    data=raw if raw is not None else (json.dumps(body,ensure_ascii=False,allow_nan=False).encode() if mode[0].endswith("-response") else None)
    p=subprocess.run([binary,*mode],input=data,capture_output=True,timeout=5)
    if p.returncode:
        assert not p.stdout.strip(),(mode,p.stdout)
        return None
    return json.loads(p.stdout)
valid_ids=["0","42","18446744073709551615","9223372036854775808"]
invalid_ids=["","00","01","+1","-1","1.0","1e1"," 1","1 ","1/2","1?2","1%2F","18446744073709551616","9"*21,"٤٢","42\n"]
req_count=0;bad_count=0
def check(args,path):
    global req_count
    assert run(*args)==dict(method="GET",path=path),args
    req_count+=1
def reject(args):
    global bad_count
    assert run(*args) is None,args
    bad_count+=1
for ident in valid_ids:
    for q in ["none","true","false"]:
        suffix="" if q=="none" else "?with_localizations="+q
        check(("app-command-cores-request",ident,q),f"/api/v10/applications/{ident}/commands{suffix}")
        check(("guild-command-cores-request",ident,"44",q),f"/api/v10/applications/{ident}/guilds/44/commands{suffix}")
        check(("guild-command-cores-request","42",ident,q),f"/api/v10/applications/42/guilds/{ident}/commands{suffix}")
    check(("app-command-core-request",ident,"43"),f"/api/v10/applications/{ident}/commands/43")
    check(("app-command-core-request","42",ident),f"/api/v10/applications/42/commands/{ident}")
    check(("guild-command-core-request",ident,"44","43"),f"/api/v10/applications/{ident}/guilds/44/commands/43")
    check(("guild-command-core-request","42",ident,"43"),f"/api/v10/applications/42/guilds/{ident}/commands/43")
    check(("guild-command-core-request","42","44",ident),f"/api/v10/applications/42/guilds/44/commands/{ident}")
for ident in invalid_ids:
    reject(("app-command-cores-request",ident,"none"))
    reject(("app-command-core-request",ident,"43"))
    reject(("app-command-core-request","42",ident))
    reject(("guild-command-cores-request",ident,"44","true"))
    reject(("guild-command-cores-request","42",ident,"false"))
    reject(("guild-command-core-request",ident,"44","43"))
    reject(("guild-command-core-request","42",ident,"43"))
    reject(("guild-command-core-request","42","44",ident))
def project(x):
    core={**{k:None for k in optional},**{k:v for k,v in x.items() if k in ((set(base)-{"options"})|set(optional))}}
    return {"command":core,"present":{**{k:k in x for k in presence},"options_empty_present":"options" in x}}
def collection(xs):return {"commands":None if xs is None else [project(x) for x in xs]}
def without(x,*keys):return {k:v for k,v in x.items() if k not in keys}
positive=[base,guild,without(base,"options"),dict(base,name="北"*32,description="Ä"*100),
          dict(base,id="18446744073709551615",version="9223372036854775808",default_member_permissions="0"),
          dict(base,default_member_permissions="18446744073709551616"),
          dict(base,name_localized="fixture local",description_localized="localized",name_localizations={"de":"beispiel"},description_localizations={"de":"Beispiel"}),
          dict(base,name_localizations=None,description_localizations=None,contexts=None,default_permission=None),
          dict(base,name_localizations={},description_localizations={},contexts=[],integration_types=[]),
          dict(base,contexts=[2,0,1],integration_types=[1,0],dm_permission=False,default_permission=True,nsfw=False),
          dict(without(base,"options"),type=2,name="Show summary",description=""),
          dict(without(base,"options"),type=3,name="Show message",description=""),
          dict(without(base,"options"),type=4,name="Open demo",handler=1),
          dict(without(base,"options"),type=4,name="Open demo",handler=2),
          dict(base,future=1)]
for body in positive:
    got=run("app-command-core-response",body=body);assert got==project(body),(got,body)
negative=[None,[],{}]
for key in without(base,"options"):
    negative.append(without(base,key))
for k,vs in {"id":[None,42,"01","1/2","18446744073709551616"],"application_id":[None,42,"01"],"version":[None,42,"01"],
             "default_member_permissions":[0,True,"-1","1.0"," 1",""],"type":[None,True,0,5,"1"],
             "name":[None,42,"","北"*33],"description":[None,42,"","x"*101],"options":[None,{},[None],[{"type":3,"name":"fixture","description":"Example"}]],
             "name_localized":[None,42],"description_localized":[None,42],"name_localizations":[False,[],{"de":None}],"description_localizations":[[],{"de":42}],
             "guild_id":[None,42,"01"],"dm_permission":[None,0],"default_permission":[0,"true"],"nsfw":[None,"true"],
             "contexts":[{},[None],[0,0],[3],[True],[1.5]],"integration_types":[None,{},[1,1],[2],[True]],
             "handler":[None,0,1,2,3]}.items():
    negative.extend(dict(base,**{k:v}) for v in vs)
negative.extend([dict(without(base,"options"),type=2),dict(base,type=3,description=""),dict(without(base,"options"),type=4,handler=3)])
for body in negative:assert run("app-command-core-response",body=body) is None,body
gpos=[None,[],[base],[dict(base,id=str(i)) for i in range(128)],[dict(without(base,"options"),type=2,description="")]]
gup=[None,[],[guild],[dict(guild,id=str(i)) for i in range(128)],[dict(guild,id="43"),dict(base,id="44")]]
for x in gpos:assert run("app-command-cores-response","42",body=x)==collection(x)
for x in gup:assert run("guild-command-cores-response","42","44",body=x)==collection(x)
global_negative=[{},[None],[guild],[dict(base,application_id="44")],[base,base],[base,{}],[dict(base,id=str(i)) for i in range(129)],
                 [dict(base,options=[{"type":3,"name":"option","description":"Fixture"}])]]
guild_negative=[{},[None],[dict(guild,guild_id="45")],[dict(guild,application_id="44")],[guild,guild],[guild,{}],
                [dict(guild,id=str(i)) for i in range(129)],[dict(guild,options=[{}])]]
for x in global_negative:assert run("app-command-cores-response","42",body=x) is None,x
for x in guild_negative:assert run("guild-command-cores-response","42","44",body=x) is None,x
assert run("app-command-cores-response","04",body=[]) is None
assert run("guild-command-cores-response","42","04",body=[]) is None
wire=json.dumps(base,separators=(",",":"),ensure_ascii=False)
raw_cases=[(("app-command-core-response",),wire.replace('"id":"43"','"id":"43","id":"44"')),
           (("app-command-core-response",),wire[:-1]),(("app-command-core-response",),wire.replace('"fixture"','"\\ud800"')),
           (("app-command-core-response",),wire.replace('"fixture"','"'+("x"*65536)+'"')),
           (("app-command-core-response",),wire.replace('"options":[]','"options":[],"name_localizations":{"de":"x","de":"y"}')),
           (("app-command-cores-response","42"),'['+wire.replace('"options":[]','"options":[],"future":{"k":1,"k":2}')+']')]
for mode,raw in raw_cases:assert run(*mode,raw=raw.encode()) is None
def outcome(kind,code=0,response=None):return dict(kind=kind,code=code,retry_after_ms=0,**{"global":False},response=response)
facade_cases=[
(("app-command-cores-demo","42","true"),outcome("ok",response=collection([base]))),
(("app-command-cores-demo","42","false"),outcome("ok",response=collection([base]))),
(("app-command-cores-demo","44","none"),outcome("malformed")),
(("app-command-cores-demo","45","none"),outcome("ok",response=collection(None))),
(("app-command-cores-demo","04","none"),outcome("invalid_id")),
(("guild-command-cores-demo","42","44","false"),outcome("ok",response=collection([guild]))),
(("guild-command-cores-demo","42","45","none"),outcome("malformed")),
(("app-command-core-demo","42","43"),outcome("ok",response=project(base))),
(("app-command-core-demo","42","44"),outcome("malformed")),
(("app-command-core-demo","44","43"),outcome("malformed")),
(("app-command-core-demo","42","45"),outcome("stop",50001)),
(("app-command-core-demo","42","04"),outcome("invalid_id")),
(("guild-command-core-demo","42","44","43"),outcome("ok",response=project(guild))),
(("guild-command-core-demo","42","44","44"),outcome("malformed")),
(("guild-command-core-demo","42","45","43"),outcome("malformed"))]
for args,want in facade_cases:assert run(*args)==want,args
print(f"Application Command core independent requests: {req_count}/{req_count} exact, {bad_count}/{bad_count} invalid")
print(f"Application Command core response: {len(positive)}/{len(positive)} exact, {len(negative)}/{len(negative)} invalid")
print(f"Application Command global nullable list: {len(gpos)}/{len(gpos)} exact, {len(global_negative)+1}/{len(global_negative)+1} invalid")
print(f"Application Command guild nullable list: {len(gup)}/{len(gup)} exact, {len(guild_negative)+1}/{len(guild_negative)+1} invalid")
print(f"Application Command raw controls: {len(raw_cases)}/{len(raw_cases)}; synthetic facades: {len(facade_cases)}/{len(facade_cases)} exact")
