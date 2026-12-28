"""Independent offline passive Component Emoji display fixture oracle."""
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
base=dict(name="😀")
def project(obj):
    return dict(id=obj.get("id"),name=obj["name"],animated=obj.get("animated"),id_present="id" in obj)
def decode(obj):return run(a.binary,"component-emoji-display",wire=wire(obj))
def external(obj):return run(a.consumer,wire=wire(obj))
# Product of three ID-presence states and three animation metadata states.
good=[]
for id_fields in ({},{"id":None},{"id":"42"}):
    for animated_fields in ({},{"animated":False},{"animated":True}):
        good.append(dict(base,**id_fields,**animated_fields))
good += [dict(base,id="0"),dict(base,id="18446744073709551615",animated=False),
         dict(base,name="a"),dict(base,name="a"*64),dict(base,name="😀"*64),
         dict(base,name="e\u0301"),dict(base,name="日本語"),dict(base,name="👨‍👩‍👧‍👦"),
         dict(base,name="  unnormalized  "),dict(base,name="line\nfeed"),
         dict(base,extra={"fixture":True,"display":["not returned"]}),
         dict(base,id=None,animated=False,extra={"fixture":[{}]*128})]
for obj in good:
    assert decode(obj)==project(obj),("native",obj)
    assert external(obj)==project(obj),("external",obj)
negative=[{},[],[base],None,True,42,"emoji",{"id":"42"},{"animated":False}]
for key,values in {
 "id":[False,True,42,42.0,"","00","042","-1","1.0","18446744073709551616","9"*21,"42/43","٤٢",[],{}],
 "name":[None,False,42,[],{},"","x"*65,"😀"*65],
 "animated":[None,0,1,1.0,"true","false",[],{}]
}.items():negative += [dict(base,**{key:x}) for x in values]
for obj in negative:
    assert decode(obj) is None,("bad native",str(obj)[:1000])
    assert external(obj) is None,("bad external",str(obj)[:1000])
assert decode(base)==decode(dict(base,extra={"fixture":"omitted"}))
raw=json.dumps(dict(base,id="42",animated=True),separators=(',',':'),ensure_ascii=False)
raw_cases=[raw.replace('"id":"42"','"id":"42","id":"43"'),
           raw.replace('"animated":true','"animated":true,"animated":false'),
           raw.replace('"name":"😀"','"name":"😀","name":"other"'),
           raw.replace('"name":"😀"','"name":"😀","extra":{"x":1,"x":2}'),
           raw[:-1],raw.replace('"😀"','"\\ud800"'),
           raw.replace('"😀"','"'+"x"*65536+'"'),
           raw.replace('"name":"😀"','"name":"😀","extra":'+'['*17+'0'+']'*17),
           raw.replace('"name":"😀"','"name":"😀","extra":'+json.dumps(list(range(129))))]
for b in raw_cases:
    assert run(a.binary,"component-emoji-display",wire=b,allow_error=True) is None
    assert run(a.consumer,wire=b,allow_error=True) is None
print(f"Component Emoji display decoder and external consumer {len(good)}/{len(good)} exact each, {len(negative)}/{len(negative)} invalid each; ID absent/null/value x animation absent/false/true 9/9; extra omission parity 1/1; raw controls {len(raw_cases)}/{len(raw_cases)} each native/external")
