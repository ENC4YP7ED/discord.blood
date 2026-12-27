"""Independently authored synthetic native SDK oracle; no network or data access."""
from pathlib import Path
import itertools,json,subprocess,sys
binary=str(Path(sys.argv[1]).resolve())
stage=dict(guild_id="1",channel_id="42",topic="Synthetic stage",privacy_level=2,id="99",discoverable_disabled=True,guild_scheduled_event_id=None)
meta=dict(type=3,key="fixture",name="Example",description="Synthetic metadata")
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
    assert run("stage-request",ident)==dict(method="GET",path=f"/api/v10/stage-instances/{ident}")
    assert run("role-metadata-request",ident)==dict(method="GET",path=f"/api/v10/applications/{ident}/role-connections/metadata")
for ident in invalid_ids:
    assert run("stage-request",ident) is None
    assert run("role-metadata-request",ident) is None
spos=[{**stage,"privacy_level":p,"guild_scheduled_event_id":e,"discoverable_disabled":d} for p,e,d in itertools.product((1,2),(None,"18446744073709551615"),(False,True))]
spos.extend([{**stage,"topic":"Fiktion Ä北"},{**stage,"future":{"meta":"ignored"}}])
for x in spos:
    assert run("stage-response",body=x)=={k:x[k] for k in stage}
sneg=[None,[],{}]
for field in stage:
    o=dict(stage);o.pop(field);sneg.append(o)
for field in ("guild_id","channel_id","id","guild_scheduled_event_id"):
    for bad in (1,True,{},[],"01","-1","18446744073709551616","1/2"):
        sneg.append({**stage,field:bad})
for bad in (None,0,3,-1,1.0,"2",True,[]):
    sneg.append({**stage,"privacy_level":bad})
for bad in (None,True,1,{}):
    sneg.append({**stage,"topic":bad})
for bad in (None,1,0,"true",[]):
    sneg.append({**stage,"discoverable_disabled":bad})
for x in sneg: assert run("stage-response",body=x) is None,x

def row(x):
    return {"value":{"name_localizations":None,"description_localizations":None,**{k:v for k,v in x.items() if k in {"type","key","name","description","name_localizations","description_localizations"}}},"name_localizations_present":"name_localizations" in x,"description_localizations_present":"description_localizations" in x}
mpos=[None,[]]
for t in range(1,9):
    mpos.append([{**meta,"type":t}])
for n,d in itertools.product((None,{},{"de":"Beispiel","ja":"例"}),repeat=2):
    mpos.append([{**meta,"name_localizations":n,"description_localizations":d}])
mpos.extend([[{**meta,"future":{"meta":"ignored"}}],[{**meta,"key":f"fixture_{i}"} for i in range(128)]])
for x in mpos:
    assert run("role-metadata-response",body=x)=={"items":None if x is None else [row(q) for q in x]},x
mneg=[{},0,[None],[0],[{}],[meta,meta]]
for k in meta:
    o=dict(meta);o.pop(k);mneg.append([o])
for bad in (-1,0,9,1.0,"1",None,True,[],{}):
    mneg.append([{**meta,"type":bad}])
for k in ("key","name","description"):
    for bad in (1,True,None,[],{}):mneg.append([{**meta,k:bad}])
for k in ("name_localizations","description_localizations"):
    for bad in (0,False,"x",[],{"de":0},{"de":None},{"de":[]}):
        mneg.append([{**meta,k:bad}])
mneg.append([{**meta,"key":f"fixture_{i}"} for i in range(129)])
for x in mneg:assert run("role-metadata-response",body=x) is None,x

stage_wire=json.dumps(stage,separators=(",",":"))
metadata_wire=json.dumps([meta],separators=(",",":"))
raw_cases=[
("stage-response",stage_wire[:-1]),
("stage-response",stage_wire.replace('"topic":"Synthetic stage"','"topic":"\\ud800"')),
("stage-response",stage_wire.replace('"channel_id":"42"','"channel_id":"42","channel_id":"43"')),
("stage-response",stage_wire.replace('"topic":"Synthetic stage"','"topic":"'+("x"*65536)+'"')),
("role-metadata-response",metadata_wire[:-1]),
("role-metadata-response",metadata_wire.replace('"name":"Example"','"name":"\\ud800"')),
("role-metadata-response",metadata_wire.replace('"type":3','"type":3,"type":4')),
("role-metadata-response",metadata_wire.replace('"description":"Synthetic metadata"','"description":"'+("x"*65536)+'"')),
("role-metadata-response",metadata_wire.replace('"name":"Example"','"name":"Example","name_localizations":{"de":"x","de":"y"}'))]
for mode,x in raw_cases:assert run(mode,raw=x.encode()) is None,(mode,x[:100])

def outcome(kind,code=0,result=None):
    return dict(kind=kind,code=code,retry_after_ms=0,**{"global":False},result=result)
assert run("stage-demo","42")==outcome("ok",result=stage)
assert run("stage-demo","43")==outcome("malformed")
assert run("stage-demo","45")==outcome("stop",50001)
assert run("stage-demo","04")==outcome("invalid_id")
m={**meta,"name_localizations":{"de":"Beispiel"},"description_localizations":None}
assert run("role-metadata-demo","42")==outcome("ok",result={"items":[row(m)]})
assert run("role-metadata-demo","43")==outcome("ok",result={"items":None})
assert run("role-metadata-demo","44")==outcome("malformed")
assert run("role-metadata-demo","45")==outcome("stop",50001)
assert run("role-metadata-demo","04")==outcome("invalid_id")
print(f"Read metadata independent routes: {2*len(valid_ids)}/{2*len(valid_ids)} exact, {2*len(invalid_ids)}/{2*len(invalid_ids)} invalid")
print(f"Stage Instance independent response: {len(spos)}/{len(spos)} exact, {len(sneg)}/{len(sneg)} invalid")
print(f"Role Connections Metadata independent response: {len(mpos)}/{len(mpos)} exact, {len(mneg)}/{len(mneg)} invalid")
print(f"Read metadata malformed raw controls: {len(raw_cases)}/{len(raw_cases)}; synthetic facades: 9/9 exact")
