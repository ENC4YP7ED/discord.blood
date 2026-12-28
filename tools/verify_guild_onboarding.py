"""Independent authored fixture oracle for the read-only onboarding SDK consumer."""
import argparse,json,subprocess
p=argparse.ArgumentParser()
p.add_argument('--binary',required=True)
p.add_argument('--consumer',required=True)
a=p.parse_args()
def run(binary,*mode,wire="",allow_error=False):
    r=subprocess.run([binary,*mode],input=wire,text=True,capture_output=True,timeout=3)
    if r.returncode:
        assert allow_error and not r.stdout.strip(), r.stderr
        return None
    return json.loads(r.stdout)
def decode(obj):return run(a.binary,"guild-onboarding-response",wire=json.dumps(obj))
def facade(obj,status=200,allow_error=False):
    return run(a.consumer,wire=json.dumps(dict(status=status,retry_after_ms=0,body=json.dumps(obj))),allow_error=allow_error)
base=dict(guild_id="42",prompts=[],default_channel_ids=[],enabled=False,mode=0)
option=dict(id="44",title="fixture",description=None,role_ids=["45"],channel_ids=["46"])
prompt=dict(id="43",title="fixture",options=[option],single_select=False,required=True,in_onboarding=True,type=0)
def project(obj):
    prompts=[]
    for pr in obj["prompts"]:
        opts=[]
        for opt in pr["options"]:
            e=opt.get("emoji")
            opts.append({**{"emoji_id":None,"emoji_name":None,"emoji_animated":None},**opt,
                         "emoji":None if e is None else {"animated":None,**e}})
        prompts.append(dict(pr,options=opts))
    return dict(obj,prompts=prompts)
common={"kind":"ok","code":0,"retry_after_ms":0,"global":False}
def withopt(opt):return dict(base,prompts=[dict(prompt,options=[opt])])
good=[base,dict(base,mode=1,enabled=True,default_channel_ids=["0","18446744073709551615"],prompts=[dict(prompt,type=1)]),withopt(option),
withopt(dict(option,description="fixture",emoji=dict(id=None,name="fixture",animated=False))),
withopt(dict(option,emoji=dict(id="45",name=None))),
withopt(dict(option,emoji_id="45",emoji_name="fixture",emoji_animated=True))]
for obj in good:
    assert decode(obj)==project(obj)
    assert facade(obj)==dict(common,response=project(obj))
negative=[{},[],None]
for k in base:
    bad=dict(base);del bad[k];negative.append(bad)
for k,vs in {"guild_id":[None,42,"01","18446744073709551616"],"enabled":[None,0],"mode":[-1,2,True,1.0],"default_channel_ids":[None,[1],["01"],["44","44"]],"prompts":[None,[{}],[prompt,prompt],[prompt,dict(prompt,id="47")]]}.items():negative.extend(dict(base,**{k:v}) for v in vs)
for k in prompt:
    bad=dict(prompt);del bad[k];negative.append(dict(base,prompts=[bad]))
for k,vs in {"type":[None,2,False,1.0],"id":["01",42],"title":[None,42],"single_select":[1],"required":[None],"in_onboarding":[0],"options":[None,[{}],[option,option]]}.items():
    negative.extend(dict(base,prompts=[dict(prompt,**{k:v})]) for v in vs)
for k in option:
    bad=dict(option);del bad[k];negative.append(withopt(bad))
for k,vs in {"id":[None,42,"01"],"title":[None,42],"description":[False,42],"role_ids":[None,[42],["01"],["45","45"]],"channel_ids":[None,[42],["46","46"]],"emoji":[None,False,{},{"id":None},{"name":None},{"id":"01","name":None},{"id":None,"name":0},{"id":None,"name":None,"animated":None}],"emoji_id":[None,42,"01"],"emoji_name":[None,42],"emoji_animated":[None,1]}.items():
    negative.extend(withopt(dict(option,**{k:v})) for v in vs)
malformed=dict(common,kind="malformed",response=None)
for obj in negative:
    assert decode(obj) is None,obj
    assert facade(obj)==malformed,obj
assert facade(dict(base,guild_id="43"))==malformed
assert facade({"code":50001,"message":"synthetic"},403)==dict(common,kind="stop",code=50001,response=None)
assert run(a.consumer,"request")=={"method":"GET","path":"/api/v10/guilds/42/onboarding"}
assert run(a.binary,"guild-onboarding-demo")==dict(common,response=project(base))
for sid in ("0","42","18446744073709551615"):
    assert run(a.binary,"guild-onboarding-request",sid)=={"method":"GET","path":f"/api/v10/guilds/{sid}/onboarding"}
for sid in ("","01","-1","42/3","42?x=2","18446744073709551616"):
    assert run(a.binary,"guild-onboarding-request",sid) is None
wire=json.dumps(withopt(option),separators=(',',':'))
raw=[wire.replace('"mode":0','"mode":0,"mode":1'),wire.replace('"title":"fixture"','"title":"fixture","title":"other"'),wire[:-1],wire.replace('"fixture"','"\\ud800"'),wire.replace('"fixture"','"'+"x"*65536+'"')]
for b in raw:assert run(a.binary,"guild-onboarding-response",wire=b,allow_error=True) is None
print(f"Onboarding decoder {len(good)}/{len(good)} exact {len(negative)}/{len(negative)} invalid; independent consumer {len(good)}/{len(good)} exact {len(negative)+2}/{len(negative)+2} negatives; request 4/4 exact 6/6 invalid; raw 5/5; synthetic demo 1/1")
