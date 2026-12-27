"""Independent, synthetic native-process oracle for the two guild read routes."""
import argparse
import json
import subprocess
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
good_ids=("0","42","18446744073709551615")
bad_ids=("","00","-1","+1","1/2","%31","1?x=2","1#x","１２","18446744073709551616")
for mode,suffix in (("guild-vanity-request","vanity-url"),("guild-welcome-request","welcome-screen")):
    for sid in good_ids:
        assert run(mode,sid)=={"method":"GET","path":f"/api/v10/guilds/{sid}/{suffix}"}
    for sid in bad_ids:
        assert run(mode,sid) is None
vp=[{"code":c,"uses":u,**extra} for c in (None,"fixture") for u in (-2147483648,0,2147483647)
    for extra in ({},{"error":None},{"error":{"message":"fixture","code":-2147483648}})]
for obj in vp:
    assert decode("guild-vanity-response",obj)=={"value":{"error":None,**obj},"error_present":"error" in obj}
vn=[{},[],{"code":None},{"uses":0}]
vn += [{"code":v,"uses":0} for v in (1,False,[],{})]
vn += [{"code":None,"uses":v} for v in (-2147483649,2147483648,1.0,True,None,"0")]
vn += [{"code":None,"uses":0,"error":v} for v in (False,{},{"message":"x"},{"code":0},{"message":1,"code":0},{"message":"x","code":2147483648})]
for obj in vn: assert decode("guild-vanity-response",obj) is None
channel={"channel_id":"43","description":"fixture","emoji_id":None,"emoji_name":None}
wp=[{"description":d,"welcome_channels":cs} for d in (None,"fixture") for cs in ([],[channel],[channel,dict(channel,channel_id="18446744073709551615",emoji_id="0",emoji_name="fixture")])]
for obj in wp: assert decode("guild-welcome-response",obj)==obj
wn=[{},[],{"description":None},{"welcome_channels":[]},{"description":1,"welcome_channels":[]},{"description":None,"welcome_channels":None}]
for key in channel:
    c=dict(channel);del c[key];wn.append({"description":None,"welcome_channels":[c]})
for key,vals in {"channel_id":[None,42,*bad_ids],"description":[None,42],"emoji_id":[42,*bad_ids],"emoji_name":[42,False]}.items():
    wn.extend({"description":None,"welcome_channels":[dict(channel,**{key:v})]} for v in vals)
wn.append({"description":None,"welcome_channels":[channel,False]})
for obj in wn: assert decode("guild-welcome-response",obj) is None
raw={"guild-vanity-response":['{"code":null,"code":"x","uses":0}','{"code":"\\ud800","uses":0}','{"code":null,"uses":0','{"code":"'+"x"*65536+'","uses":0}'],
     "guild-welcome-response":['{"description":null,"description":"x","welcome_channels":[]}','{"description":"\\ud800","welcome_channels":[]}','{"description":null,"welcome_channels":[','{"description":"'+"x"*65536+'","welcome_channels":[]}']}
for mode,cases in raw.items():
    for wire in cases: assert run(mode,wire=wire,allow_error=True) is None
base={"kind":"ok","code":0,"retry_after_ms":0,"global":False}
assert run("guild-vanity-demo")==dict(base,response={"value":{"code":None,"uses":0,"error":None},"error_present":False})
assert run("guild-welcome-demo")==dict(base,response={"description":None,"welcome_channels":[channel]})
print(f"Routes: {2*len(good_ids)}/{2*len(good_ids)} exact; {2*len(bad_ids)}/{2*len(bad_ids)} rejected")
print(f"Vanity responses: {len(vp)}/{len(vp)} exact; {len(vn)}/{len(vn)} invalid rejected")
print(f"Welcome responses: {len(wp)}/{len(wp)} exact; {len(wn)}/{len(wn)} invalid rejected")
print("Raw malformed: 8/8; synthetic facade: 2/2; no network")

# Integration adds the shared bounded unique-key validator to both models.
for mode,wire in (("guild-vanity-response",'{"code":null,"uses":0,"future":{"k":1,"k":2}}'),("guild-welcome-response",'{"description":null,"welcome_channels":[],"future":{"k":1,"k":2}}')):
    assert run(mode,wire=wire,allow_error=True) is None
assert decode("guild-welcome-response",{"description":None,"welcome_channels":[channel]*129}) is None
print("Guild integrated unique-key/width controls: 3/3 refused")
