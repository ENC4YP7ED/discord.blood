"""Independent offline compact Sticker Item display fixture oracle."""
import argparse, json, subprocess
p=argparse.ArgumentParser()
p.add_argument("--binary",required=True)
p.add_argument("--consumer",required=True)
a=p.parse_args()
def run(binary,*mode,wire="",allow_error=False):
    r=subprocess.run([binary,*mode],input=wire,text=True,capture_output=True,timeout=4)
    if r.returncode:
        assert allow_error and not r.stdout.strip(),(r.returncode,r.stdout,r.stderr)
        return None
    return json.loads(r.stdout)
def wire(obj):return json.dumps(obj,ensure_ascii=False)
base=dict(id="42",name="Display item",format_type=1)
fields=("id","name","format_type")
def project(obj):return {k:obj[k] for k in fields}
def decode(obj):return run(a.binary,"sticker-item-display",wire=wire(obj))
def external(obj):return run(a.consumer,"item",wire=wire(obj))
def decode_list(obj):return run(a.binary,"sticker-item-displays",wire=wire(obj))
def external_list(obj):return run(a.consumer,"list",wire=wire(obj))
good=[dict(base,format_type=t) for t in (1,2,3,4)]
good += [dict(base,id="0"),dict(base,id="18446744073709551615"),
         dict(base,name="a"),dict(base,name="a"*100),dict(base,name="😀"*100),
         dict(base,name="e\u0301"),dict(base,name="  unnormalized  "),
         dict(base,extra={"fixture":True,"display":["not returned"]}),
         dict(base,name="日本語"),dict(base,name="line\nfeed")]
for obj in good:
    assert decode(obj)==project(obj),("native item",obj)
    assert external(obj)==project(obj),("external item",obj)
negative=[{},[],[base],None,True,42,"item"]
for key in fields:
    b=dict(base);del b[key];negative.append(b)
for key,values in {
 "id":[None,True,42,42.0,"","00","042","-1","1.0","18446744073709551616","9"*21,"42/43","٤٢"],
 "name":[None,False,42,[],{},"","x"*101,"😀"*101],
 "format_type":[None,False,True,"1",0,-1,5,2147483648,18446744073709551615,1.0,1.5,[],{}]
}.items():negative += [dict(base,**{key:x}) for x in values]
for obj in negative:
    assert decode(obj) is None,("bad native item",str(obj)[:1000])
    assert external(obj) is None,("bad external item",str(obj)[:1000])
second=dict(base,id="43",name="Second",format_type=4)
lists=[[],[base],[base,second,base], [dict(base,format_type=1),dict(base,format_type=4)],
       [base,dict(base,name="same ID distinct display"),base],
       [dict(base,extra={"fixture":True})], [dict(base,id=str(i)) for i in range(128)],
       [base]*128, [dict(base,name="😀"*100,format_type=3),second]]
for obj in lists:
    expected=[project(x) for x in obj]
    assert decode_list(obj)==expected,("native list",str(obj)[:1000])
    assert external_list(obj)==expected,("external list",str(obj)[:1000])
bad_lists=[{},None,True,42,"[]",{"items":[base]},[None],[True],[base,{}],[base,dict(base,format_type=5)],
           [base,dict(base,name="x"*101)], [base]*129]
for obj in bad_lists:
    assert decode_list(obj) is None,("bad native list",str(obj)[:1000])
    assert external_list(obj) is None,("bad external list",str(obj)[:1000])
# Compact objects are not accepted as full Sticker or Pack responses. The
# unchanged full model keeps its original nullable-format contract.
for obj in good[:4]:
    assert run(a.binary,"sticker-response",wire=wire(obj)) is None
legacy=[]
for t in (1,2,3,4,None):
    full=dict(base,format_type=t,type=1,tags="synthetic",description=None,pack_id="77",sort_value=0)
    assert run(a.binary,"sticker-response",wire=wire(full))==dict(standard=full,guild=None)
    expected=project(full) if t is not None else None
    assert decode(full)==expected
    legacy.append(full)
pack=dict(id="77",sku_id="78",name="Synthetic pack",description="display",stickers=[legacy[0]])
pack_expected=dict(pack,cover_sticker_id=None,banner_asset_id=None)
assert run(a.binary,"sticker-pack-response",wire=wire(pack))==pack_expected
assert run(a.binary,"sticker-pack-response",wire=wire(dict(pack,stickers=[base]))) is None
# Raw controls check both independently linked callers. Duplicate keys even
# in discarded extra values, malformed/surrogate/oversize/depth/width policy.
raw=json.dumps(base,separators=(',',':'),ensure_ascii=False)
raw_cases=[raw.replace('"id":"42"','"id":"42","id":"43"'),
           raw.replace('"format_type":1','"format_type":1,"format_type":2'),
           raw.replace('"name":"Display item"','"name":"Display item","extra":{"x":1,"x":2}'),
           raw[:-1],raw.replace('"Display item"','"\\ud800"'),
           raw.replace('"Display item"','"'+ "x"*65536+'"'),
           raw.replace('"name":"Display item"','"name":"Display item","extra":'+'['*17+'0'+']'*17),
           raw.replace('"name":"Display item"','"name":"Display item","extra":'+json.dumps(list(range(129))))]
for b in raw_cases:
    assert run(a.binary,"sticker-item-display",wire=b,allow_error=True) is None
    assert run(a.consumer,"item",wire=b,allow_error=True) is None
    assert run(a.binary,"sticker-item-displays",wire="["+b+"]",allow_error=True) is None
    assert run(a.consumer,"list",wire="["+b+"]",allow_error=True) is None
print(f"Sticker Item display decoder and external item {len(good)}/{len(good)} exact each, {len(negative)}/{len(negative)} invalid each; four documented format discriminators; raw array decoder/external {len(lists)}/{len(lists)} exact each, {len(bad_lists)}/{len(bad_lists)} invalid each; ordered repeats preserved; legacy full Sticker 5/5 exact, compact 4/4 refused, full-format compact parity 5/5; legacy pack 1/1 exact and 1/1 compact refused; raw controls {len(raw_cases)}/{len(raw_cases)} each item/list and external/native")
