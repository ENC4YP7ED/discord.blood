"""Synthetic independent request/response oracle. Never connects to Discord."""
from pathlib import Path
import itertools
import json
import subprocess
import sys

binary = str(Path(sys.argv[1]).resolve())
base = dict(id="fixture",name="Example region",custom=False,deprecated=True,optimal=False)
global_path = "/api/v10/voice/regions"

def run(*mode, body=None, raw=None):
    data = raw if raw is not None else (json.dumps(body,ensure_ascii=False).encode() if mode[0]=="voice-regions-response" else None)
    p=subprocess.run([binary,*mode],input=data,capture_output=True,timeout=5)
    if p.returncode:
        assert not p.stdout.strip(),(mode,p.stdout)
        return None
    return json.loads(p.stdout)

assert run("voice-regions-request")==dict(method="GET",path=global_path)
valid_ids=["0","1","42","18446744073709551615","9223372036854775808"]
for ident in valid_ids:
    assert run("guild-voice-regions-request",ident)==dict(method="GET",path=f"/api/v10/guilds/{ident}/regions")
bad_ids=["","00","01","+1","-1","1.0","1e1"," 1","1 ","1/2","1?2","1%2F","18446744073709551616","9"*21,"٤٢","42\n"]
for ident in bad_ids:
    assert run("guild-voice-regions-request",ident) is None,ident

# Preserve valid null/empty distinctly from invalid input and forward-compatible
# unknown fields without claiming unknown data types are supported.
positive=[(None,None),([],[]),([base],[base])]
for a,b,c in itertools.product((False,True),repeat=3):
    region={**base,"custom":a,"deprecated":b,"optimal":c}
    positive.append(([region],[region]))
unicode_region={**base,"id":"fixture-north","name":"Fiktion Ä北"}
positive.append(([unicode_region],[unicode_region]))
many=[{**base,"id":f"fixture-{i}"} for i in range(128)]
positive.append((many,many))
positive.append(([{**base,"future":{"label":"ignored"}}],[base]))
for document,want in positive:
    assert run("voice-regions-response",body=document)=={"regions":want},document

negative=[{},True,0,"text",[None],[False],[1],["wrong"],[[]],[{}],[base,base]]
for key in base:
    row=dict(base);row.pop(key);negative.append([row])
for key in ("id","name"):
    for bad in (None,1,True,{},[],"","X"*257):
        negative.append([{**base,key:bad}])
for key in ("custom","deprecated","optimal"):
    for bad in (None,0,1,"true",{},[]):
        negative.append([{**base,key:bad}])
negative.append(many+[{**base,"id":"fixture-overflow"}])
for document in negative:
    assert run("voice-regions-response",body=document) is None,document

raw=json.dumps([base],separators=(",",":"))
for body in (raw.replace('"id":"fixture"','"id":"fixture","id":"other"'),
             raw.replace('"custom":false','"custom":false,"custom":true'),
             raw.replace('"Example region"','"\\ud800"'),raw[:-1],
             raw.replace('"Example region"','"'+("x"*65536)+'"'),
             raw.replace('"name":"Example region"','"name":"Example region","future":{"k":1,"k":2}')):
    assert run("voice-regions-response",raw=body.encode()) is None

def outcome(kind,code=0,result=None):
    return dict(kind=kind,code=code,retry_after_ms=0,**{"global":False},result=result)
a=dict(id="fixture-global",name="Global fixture",custom=False,deprecated=False,optimal=True)
b=dict(id="fixture-guild",name="Guild fixture",custom=True,deprecated=False,optimal=False)
assert run("voice-regions-demo")==outcome("ok",result={"regions":[a]})
assert run("guild-voice-regions-demo","42")==outcome("ok",result={"regions":[b]})
assert run("guild-voice-regions-demo","43")==outcome("ok",result={"regions":None})
assert run("guild-voice-regions-demo","44")==outcome("malformed")
assert run("guild-voice-regions-demo","45")==outcome("stop",50001)
assert run("guild-voice-regions-demo","04")==outcome("invalid_id")
print(f"Voice Region independent request fixtures: {1+len(valid_ids)}/{1+len(valid_ids)} exact, {len(bad_ids)}/{len(bad_ids)} invalid")
print(f"Voice Region independent response fixtures: {len(positive)}/{len(positive)} exact, {len(negative)}/{len(negative)} invalid, 6/6 malformed")
print("Voice Region independent synthetic facade: 6/6 exact")
