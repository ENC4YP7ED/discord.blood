"""Independent native oracle for standard Sticker Pack metadata; no media or network."""
from pathlib import Path
import itertools,json,subprocess,sys
binary=str(Path(sys.argv[1]).resolve())
sticker=dict(id="44",name="Fixture sticker",tags="fixture",type=1,format_type=1,description=None,pack_id="42",sort_value=0)
pack=dict(id="42",sku_id="99",name="Fixture pack",description=None,stickers=[sticker],cover_sticker_id="44")
def run(*mode,body=None,raw=None):
    data=raw if raw is not None else (json.dumps(body,ensure_ascii=False).encode() if mode[0].endswith("-response") else None)
    p=subprocess.run([binary,*mode],input=data,capture_output=True,timeout=5)
    if p.returncode:
        assert not p.stdout.strip(),(mode,p.stdout)
        return None
    return json.loads(p.stdout)
valid_ids=["0","42","18446744073709551615","9223372036854775808"]
invalid_ids=["","00","01","+1","-1","1.0","1e1"," 1","1 ","1/2","1?2","1%2F","18446744073709551616","9"*21,"٤٢","42\n"]
assert run("sticker-packs-request")==dict(method="GET",path="/api/v10/sticker-packs")
for ident in valid_ids:
    assert run("sticker-pack-request",ident)==dict(method="GET",path=f"/api/v10/sticker-packs/{ident}")
for ident in invalid_ids:assert run("sticker-pack-request",ident) is None
def project(p):
    return {"cover_sticker_id":None,"banner_asset_id":None,**{k:v for k,v in p.items() if k in {"id","sku_id","name","description","stickers","cover_sticker_id","banner_asset_id"}}}
single_positive=[{**pack,"stickers":[{**sticker,"format_type":fmt,"sort_value":order}]} for fmt,order in itertools.product((None,1,2,3,4),(-2147483648,0,2147483647))]
single_positive.extend([{**pack,"stickers":[]},{**pack,"name":"Fiktion Ä北","description":"Example","banner_asset_id":"18446744073709551615"},
                       {k:v for k,v in pack.items() if k!="cover_sticker_id"},{**pack,"future":True}])
many={**pack,"stickers":[{**sticker,"id":str(100+i)} for i in range(128)]}
single_positive.append(many)
for p in single_positive:assert run("sticker-pack-response",body=p)==project(p),p
other={**pack,"id":"43","stickers":[{**sticker,"pack_id":"43","id":"45"}]}
collections=[[],[pack],[pack,other]]
for c in collections:
    assert run("sticker-packs-response",body={"sticker_packs":c})=={"sticker_packs":[project(p) for p in c]}
pneg=[{},[],None]
for k in ("id","sku_id","name","description","stickers"):
    x=dict(pack);x.pop(k);pneg.append(x)
for k in ("id","sku_id","cover_sticker_id","banner_asset_id"):
    pneg.extend([{**pack,k:v} for v in (None,1,"01","18446744073709551616","1/2",True)])
for k in ("name","description"):
    pneg.extend([{**pack,k:v} for v in (1,False,[],{})])
pneg.extend([{**pack,"name":None},{**pack,"stickers":None},{**pack,"stickers":{}},{**pack,"stickers":[None]},
             {**pack,"stickers":[sticker,sticker]},
             {**pack,"stickers":[{**sticker,"id":str(100+i)} for i in range(129)]}])
for k in sticker:
    s=dict(sticker);s.pop(k);pneg.append({**pack,"stickers":[s]})
for k,vs in {"id":[None,1,"01","18446744073709551616"],"pack_id":["43",None,"042",42],"name":[None,1,{}],"tags":[None,False,[]],
             "description":[1,{},False],"type":[0,2,True,1.0,"1",None],"format_type":[0,5,True,1.0,"1",{}],
             "sort_value":[-2147483649,2147483648,True,1.0,"1",None]}.items():
    for v in vs:pneg.append({**pack,"stickers":[{**sticker,k:v}]})
for p in pneg:assert run("sticker-pack-response",body=p) is None,p
cneg=[{},[],None,{"sticker_packs":None},{"sticker_packs":{}},{"sticker_packs":[pack,pack]},{"sticker_packs":[{**pack,"stickers":[{}]}]}]
for c in cneg:assert run("sticker-packs-response",body=c) is None,c
wire=json.dumps(pack,separators=(",",":"))
for mode,x in [
    ("sticker-pack-response",wire[:-1]),
    ("sticker-pack-response",wire.replace('"name":"Fixture pack"','"name":"\\ud800"')),
    ("sticker-pack-response",wire.replace('"id":"44"','"id":"44","id":"45"')),
    ("sticker-pack-response",wire.replace('"name":"Fixture pack"','"name":"'+("x"*65536)+'"')),
    ("sticker-pack-response",wire.replace('"name":"Fixture pack"','"name":"Fixture pack","future":{"k":1,"k":2}')),
    ("sticker-packs-response",'{"sticker_packs":[],"sticker_packs":[{}]}')]:
    assert run(mode,raw=x.encode()) is None,(mode,x[:80])
def out(kind,code=0,result=None):
    return dict(kind=kind,code=code,retry_after_ms=0,**{"global":False},result=result)
assert run("sticker-packs-demo")==out("ok",result={"sticker_packs":[project(pack)]})
assert run("sticker-pack-demo","42")==out("ok",result=project(pack))
assert run("sticker-pack-demo","43")==out("malformed")
assert run("sticker-pack-demo","44")==out("malformed")
assert run("sticker-pack-demo","45")==out("stop",10060)
assert run("sticker-pack-demo","04")==out("invalid_id")
print(f"Sticker Packs independent requests: {1+len(valid_ids)}/{1+len(valid_ids)} exact, {len(invalid_ids)}/{len(invalid_ids)} invalid")
print(f"Sticker Pack independent response: {len(single_positive)}/{len(single_positive)} exact, {len(pneg)}/{len(pneg)} invalid")
print(f"Sticker Pack collection response: {len(collections)}/{len(collections)} exact, {len(cneg)}/{len(cneg)} invalid")
print("Sticker Packs malformed raw controls: 6/6; synthetic facades: 6/6 exact")
