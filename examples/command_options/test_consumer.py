"""Independent offline application command option-tree projection oracle.
No actual commands, registration, execution, authorization or network.
"""
from pathlib import Path
import copy,itertools,json,subprocess,sys
binary=str(Path(sys.argv[1]).resolve())
fixtures=json.loads(r'''{"leaves":[{"type":3,"name":"text","description":"Synthetic option","required":true,"choices":[{"name":"Sample","value":"fixture","name_localizations":null}],"min_length":0,"max_length":100},{"type":4,"name":"integer","description":"Synthetic option","required":true,"choices":[{"name":"Min","value":-9007199254740991},{"name":"Max","value":9007199254740991}],"min_value":-9007199254740991,"max_value":9007199254740991},{"type":5,"name":"flag","description":"Synthetic option"},{"type":6,"name":"user","description":"Synthetic option"},{"type":7,"name":"channel","description":"Synthetic option","channel_types":[0,1,2,3,4,5,10,11,12,13,14,15,16]},{"type":8,"name":"role","description":"Synthetic option"},{"type":9,"name":"mentionable","description":"Synthetic option"},{"type":10,"name":"decimal","description":"Synthetic option","choices":[{"name":"Fraction","value":0.125}],"min_value":-9007199254740992,"max_value":9007199254740992},{"type":11,"name":"attachment","description":"Synthetic option","file_types":["image","video","audio",".PDF",".tar.gz"]}],"sub":{"type":1,"name":"sub","description":"Synthetic subcommand","options":[{"type":3,"name":"text","description":"Synthetic option","required":true,"choices":[{"name":"Sample","value":"fixture","name_localizations":null}],"min_length":0,"max_length":100},{"type":10,"name":"decimal","description":"Synthetic option","choices":[{"name":"Fraction","value":0.125}],"min_value":-9007199254740992,"max_value":9007199254740992}]},"group":{"type":2,"name":"group","description":"Synthetic group","options":[{"type":1,"name":"sub","description":"Synthetic subcommand","options":[{"type":3,"name":"text","description":"Synthetic option","required":true,"choices":[{"name":"Sample","value":"fixture","name_localizations":null}],"min_length":0,"max_length":100},{"type":10,"name":"decimal","description":"Synthetic option","choices":[{"name":"Fraction","value":0.125}],"min_value":-9007199254740992,"max_value":9007199254740992}]}]},"base":{"id":"43","application_id":"42","version":"1","default_member_permissions":null,"type":1,"name":"fixture","description":"Synthetic command","options":[{"type":2,"name":"group","description":"Synthetic group","options":[{"type":1,"name":"sub","description":"Synthetic subcommand","options":[{"type":3,"name":"text","description":"Synthetic option","required":true,"choices":[{"name":"Sample","value":"fixture","name_localizations":null}],"min_length":0,"max_length":100},{"type":10,"name":"decimal","description":"Synthetic option","choices":[{"name":"Fraction","value":0.125}],"min_value":-9007199254740992,"max_value":9007199254740992}]}]}]},"guild":{"id":"43","application_id":"42","version":"1","default_member_permissions":null,"type":1,"name":"fixture","description":"Synthetic command","options":[{"type":2,"name":"group","description":"Synthetic group","options":[{"type":1,"name":"sub","description":"Synthetic subcommand","options":[{"type":3,"name":"text","description":"Synthetic option","required":true,"choices":[{"name":"Sample","value":"fixture","name_localizations":null}],"min_length":0,"max_length":100},{"type":10,"name":"decimal","description":"Synthetic option","choices":[{"name":"Fraction","value":0.125}],"min_value":-9007199254740992,"max_value":9007199254740992}]}]}],"guild_id":"44"}}''')
leaves,sub,group,base,guild=(fixtures[k] for k in ("leaves","sub","group","base","guild"))
def run(*mode,body=None,raw=None):
    data=raw if raw is not None else (json.dumps(body,ensure_ascii=False,allow_nan=False).encode() if mode[0].endswith("-response") else None)
    p=subprocess.run([binary,*mode],input=data,capture_output=True,timeout=5)
    if p.returncode:
        assert not p.stdout.strip(),(mode,p.stdout)
        return None
    return json.loads(p.stdout)
def without(x,*keys):return {k:v for k,v in x.items() if k not in keys}
def option(t,name,**kw):return dict(type=t,name=name,description="Fixture",**kw)
def common(x):
    keys=("name_localized","description_localized","name_localizations","description_localizations","required")
    return {"option":{**{k:x.get(k) for k in keys},**{k:x[k] for k in ("type","name","description")}},
            "name_localizations_present":"name_localizations" in x,"description_localizations_present":"description_localizations" in x}
def choice(x,kind):
    return dict(name=x["name"],name_localized=x.get("name_localized"),name_localizations=x.get("name_localizations"),
                name_localizations_present="name_localizations" in x,
                string_value=x["value"] if kind==3 else None,
                integer_value=x["value"] if kind==4 else None,
                number_value=x["value"] if kind==10 else None)
def leaf(x):
    t=x["type"]
    return dict(common=common(x),autocomplete=x.get("autocomplete"),choices=[choice(q,t) for q in x["choices"]] if "choices" in x else None,
                channel_types=x.get("channel_types"),min_integer=x.get("min_value") if t==4 else None,max_integer=x.get("max_value") if t==4 else None,
                min_number=x.get("min_value") if t==10 else None,max_number=x.get("max_value") if t==10 else None,
                min_length=x.get("min_length"),max_length=x.get("max_length"),file_types=x.get("file_types"))
def subcommand(x):return dict(common=common(x),parameters=[leaf(o) for o in x["options"]] if "options" in x else None)
def tree(x):
    out=[]
    for o in x:
        t=o["type"]
        if t==1:out.append(dict(kind="subcommand",leaf=None,subcommand=subcommand(o),group=None))
        elif t==2:out.append(dict(kind="group",leaf=None,subcommand=None,group=dict(common=common(o),subcommands=[subcommand(y) for y in o["options"]] if "options" in o else None)))
        else:out.append(dict(kind="leaf",leaf=leaf(o),subcommand=None,group=None))
    return out
core_optional=("name_localized","name_localizations","description_localized","description_localizations","guild_id","dm_permission","default_permission","contexts","integration_types","nsfw","handler")
presence=("name_localizations","description_localizations","default_permission","contexts")
def detail(x):
    core={**{k:None for k in core_optional},**{k:v for k,v in x.items() if k in ((set(base)-{"options"})|set(core_optional))}}
    return {"core":{"command":core,"present":{**{k:k in x for k in presence},"options_empty_present":x.get("options")==[]}},
            "options":tree(x["options"]) if "options" in x else None}
def collection(xs):return {"commands":None if xs is None else [detail(x) for x in xs]}
pos=[[],leaves,[sub],[group],[group,sub],[without(sub,"options")],[without(group,"options")],
     [dict(sub,options=[])],[dict(group,options=[])],
     [option(3,"localized",name_localizations=None,description_localizations={"de":"Beispiel"},name_localized="Anzeige")],
     [option(3,"autocomplete",autocomplete=True,min_length=0,max_length=6000)],
     [option(4,"integer",autocomplete=False,min_value=-9007199254740991,max_value=9007199254740991)],
     [option(10,"decimal",min_value=-9007199254740992,max_value=9007199254740992)],
     [option(3,"strings",choices=[dict(name=str(i),value=str(i)) for i in range(25)])],
     [option(11,"files",file_types=[".a"+str(i) for i in range(10)])],
     [option(5,"x"+str(i),required=(i<12)) for i in range(25)],
     [option(3,"北"*32,choices=[{"name":"Ä"*100,"value":"北"*100}])],
     [option(7,"channel",channel_types=[])],[option(11,"files",file_types=[])],
     [option(3,"string",choices=[],autocomplete=False)],
     [option(4,"integer",choices=[{"name":"Zero","value":0,"name_localizations":{"de":"Null"},"name_localized":"Null"}])]]
pos += [[o] for o in leaves]
for x in pos:
    got=run("app-command-options-response",body=x);assert got==tree(x),(got,x)
neg=[None,{},[None],[{}]]
valid=option(3,"string")
for key in valid:neg.append([without(valid,key)])
for k,vs in {"type":[None,True,0,12,"3",3.5],"name":[None,42,"","北"*33],"description":[None,42,"","x"*101],
             "name_localized":[None,42],"description_localized":[None,42],"name_localizations":[[],{"de":42}],
             "description_localizations":[False,{"de":None}],"required":[None,1],"autocomplete":[None,"true"],
             "choices":[None,{},[None],[{}],[{"name":"","value":"x"}],[{"name":"x"*101,"value":"x"}],[{"name":"x","value":42}],
                        [{"name":"x","value":"北"*101}],[{"name":"x","value":"ok","name_localizations":{"de":None}}],
                        [{"name":str(i),"value":str(i)} for i in range(26)]],
             "min_length":[None,True,-1,6001,0.5],"max_length":[None,True,0,6001,0.5],
             "min_value":[0],"max_value":[0],"channel_types":[[]],"file_types":[[]],"options":[[]]}.items():
    neg.extend([[dict(valid,**{k:v})] for v in vs])
neg.extend([[dict(valid,min_length=2,max_length=1)],[dict(valid,choices=[],autocomplete=True)]])
for t,vs in [(4,[None,True,"1",0.5,-9007199254740992,9007199254740992]),(10,[None,True,"1",-9007199254740994,9007199254740994])]:
    for v in vs:neg.extend([[option(t,"numeric",min_value=v)],[option(t,"numeric",max_value=v)],[option(t,"numeric",choices=[{"name":"wrong","value":v}])]])
    neg.append([option(t,"numeric",min_value=2,max_value=1)])
for t in (5,6,7,8,9,11):neg.extend([[option(t,"wrong",choices=[])],[option(t,"wrong",autocomplete=False)]])
for v in [None,{},[None],[True],[6],[9],[17],[0,0],[16,16],list(range(14))]:neg.append([option(7,"channel",channel_types=v)])
for v in [None,{},[None],[""],["pdf"],["."] ,[".PDF",".pdf"],[".a/b"],[".a b"],[".a."],["."+"a"*16],["."+str(i) for i in range(11)]]:
    neg.append([option(11,"attachment",file_types=v)])
neg.extend([[sub,valid],[valid,sub],[group,valid],[sub,sub],[valid,valid],
            [option(5,"optional"),option(5,"required",required=True)],
            [option(5,"x"+str(i)) for i in range(26)],
            [dict(group,options=[group])],[dict(group,options=[valid])],[dict(sub,options=[sub])],
            [dict(sub,options=[valid,valid])],[dict(sub,options=[option(5,"optional"),option(5,"required",required=True)])],
            [dict(sub,options=None)],[dict(group,options=None)],[dict(group,options=[sub,sub])],
            [dict(sub,required=False)],[dict(group,required=True)],[dict(sub,choices=[])],[dict(group,autocomplete=False)],
            [dict(group,file_types=[])],[dict(group,channel_types=[])],[dict(sub,min_length=0)],[dict(sub,min_value=0)]])
for x in neg:assert run("app-command-options-response",body=x) is None,x
dpos=[base,guild,dict(base,options=leaves),dict(base,options=[]),without(base,"options"),dict(without(base,"options"),type=2,name="Show",description=""),
      dict(without(base,"options"),type=4,name="Open",handler=2),dict(base,contexts=None,name_localizations=None,default_permission=None)]
for x in dpos:assert run("app-command-details-response",body=x)==detail(x),x
dneg=[None,{},[base],dict(base,options=None),dict(base,options=[dict(group,options=[group])]),dict(base,type=2,description=""),
      dict(base,type=4,handler=2),dict(base,application_id="01"),dict(base,contexts=[0,0]),without(base,"version")]
for x in dneg:assert run("app-command-details-response",body=x) is None,x
global_pos=[None,[],[base],[dict(base,options=leaves)],[base,dict(base,id="44",options=[])]]
guild_pos=[None,[],[guild],[dict(guild,options=leaves)],[guild,dict(base,id="44",options=[])]]
for x in global_pos:assert run("app-command-details-list-response","42",body=x)==collection(x)
for x in guild_pos:assert run("guild-command-details-list-response","42","44",body=x)==collection(x)
global_neg=[{},[None],[guild],[dict(base,application_id="44")],[base,base],[base,dict(base,id="44",options=[{}])]]
guild_neg=[{},[None],[dict(guild,guild_id="45")],[dict(guild,application_id="44")],[guild,guild],[guild,dict(guild,id="44",options=[{}])]]
for x in global_neg:assert run("app-command-details-list-response","42",body=x) is None,x
for x in guild_neg:assert run("guild-command-details-list-response","42","44",body=x) is None,x
assert run("app-command-details-list-response","04",body=[]) is None
assert run("guild-command-details-list-response","42","04",body=[]) is None
w=json.dumps([leaves[0]],ensure_ascii=False,separators=(",",":"))
raw_cases=[w[:-1],w.replace('"name":"text"','"name":"text","name":"other"'),w.replace('"name":"text"','"name":"\\ud800"'),
           w.replace('"name":"text"','"name":"'+("x"*65536)+'"'),
           w.replace('"required":true','"required":true,"future":{"k":1,"k":2}'),
           '[{"type":10,"name":"number","description":"Fixture","min_value":1e309}]',
           '[{"type":3,"name":"nested","description":"Fixture","future":'+("["*17)+("]"*17)+'}]']
for x in raw_cases:assert run("app-command-options-response",raw=x.encode()) is None,x[:120]
def outcome(kind,code=0,response=None):return dict(kind=kind,code=code,retry_after_ms=0,**{"global":False},response=response)
cases=[
(("app-command-details-demo","42","43"),outcome("ok",response=detail(base))),
(("guild-command-details-demo","42","44","43"),outcome("ok",response=detail(guild))),
(("app-command-details-demo","42","44"),outcome("malformed")),
(("app-command-details-demo","44","43"),outcome("malformed")),
(("guild-command-details-demo","42","45","43"),outcome("malformed")),
(("guild-command-details-demo","42","44","44"),outcome("malformed")),
(("app-command-details-demo","42","45"),outcome("stop",50001)),
(("app-command-details-demo","42","04"),outcome("invalid_id")),
(("app-command-details-list-demo","42","true"),outcome("ok",response=collection([base]))),
(("app-command-details-list-demo","42","false"),outcome("ok",response=collection([base]))),
(("app-command-details-list-demo","44","none"),outcome("malformed")),
(("app-command-details-list-demo","45","none"),outcome("ok",response=collection(None))),
(("guild-command-details-list-demo","42","44","false"),outcome("ok",response=collection([guild]))),
(("guild-command-details-list-demo","42","45","none"),outcome("malformed")),
(("guild-command-details-list-demo","42","04","none"),outcome("invalid_id"))]
for args,want in cases:assert run(*args)==want,args
print(f"Application Command option tree: {len(pos)}/{len(pos)} exact, {len(neg)}/{len(neg)} invalid")
print(f"Application Command detailed response: {len(dpos)}/{len(dpos)} exact, {len(dneg)}/{len(dneg)} invalid")
print(f"Application Command detailed global list: {len(global_pos)}/{len(global_pos)} exact, {len(global_neg)+1}/{len(global_neg)+1} invalid")
print(f"Application Command detailed guild list: {len(guild_pos)}/{len(guild_pos)} exact, {len(guild_neg)+1}/{len(guild_neg)+1} invalid")
print(f"Application Command option raw controls: {len(raw_cases)}/{len(raw_cases)}; detailed synthetic facades: {len(cases)}/{len(cases)} exact")
