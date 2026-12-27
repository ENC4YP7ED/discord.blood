"""Independent authored fixture oracle for the read-only preview SDK consumer."""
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
def decode(obj):return run(a.binary,"guild-preview-response",wire=json.dumps(obj))
def facade(obj,status=200,allow_error=False):
    return run(a.consumer,wire=json.dumps(dict(status=status,retry_after_ms=0,body=json.dumps(obj))),allow_error=allow_error)
base=dict(id="42",name="fixture",icon=None,description=None,home_header=None,splash=None,discovery_splash=None,features=[],approximate_member_count=0,approximate_presence_count=0,emojis=[],stickers=[])
emoji=dict(id="43",name="fixture",roles=["44"],require_colons=True,managed=False,animated=False,available=True)
sticker=dict(id="45",name="fixture",tags="fixture",type=2,format_type=None,description=None,available=True,guild_id="42")
user=dict(id="42",username="fixture",avatar=None,discriminator="0",flags=0,public_flags=0,global_name=None,primary_guild=None)
optional=("bot","system","banner","accent_color","avatar_decoration_data","collectibles")
features="ANIMATED_BANNER ANIMATED_ICON APPLICATION_COMMAND_PERMISSIONS_V2 AUTO_MODERATION BANNER COMMUNITY CREATOR_MONETIZABLE_PROVISIONAL CREATOR_STORE_PAGE DEVELOPER_SUPPORT_SERVER DISCOVERABLE FEATURABLE INVITES_DISABLED INVITE_SPLASH MEMBER_VERIFICATION_GATE_ENABLED MORE_STICKERS NEWS PARTNERED PREVIEW_ENABLED RAID_ALERTS_DISABLED PRUNE_REQUIRES_ADMIN ROLE_ICONS ROLE_SUBSCRIPTIONS_AVAILABLE_FOR_PURCHASE ROLE_SUBSCRIPTIONS_ENABLED TICKETED_EVENTS_ENABLED VANITY_URL VERIFIED VIP_REGIONS WELCOME_SCREEN_ENABLED OFFICIAL_GAME_GUILD".split()
def project(obj):
    out=dict(obj);pres={}
    for k in ("emojis","stickers"):
        values=[];ps=[]
        for item in out[k]:
            u=item.get("user")
            values.append(dict(item,user=None if u is None else {**{k:None for k in optional},**u}))
            ps.append(None if u is None else {k:k in u for k in optional[2:]})
        out[k]=values
        pres[{"emojis":"emoji_user_presence","stickers":"sticker_user_presence"}[k]]=ps
    return dict(preview=out,**pres)
common={"kind":"ok","code":0,"retry_after_ms":0,"global":False}
good=[base,dict(base,features=features),dict(base,icon="hash",description="fixture",home_header="fixture",splash="fixture",discovery_splash="fixture"),dict(base,approximate_member_count=2147483647,approximate_presence_count=-2147483648),dict(base,emojis=[emoji],stickers=[sticker]),dict(base,emojis=[dict(emoji,user=dict(user,banner=None))],stickers=[dict(sticker,user=dict(user,accent_color=0))])]
for obj in good:
    assert decode(obj)==project(obj)
    assert facade(obj)==dict(common,response=project(obj))
negative=[{},[],None]
for k in base:
    bad=dict(base);del bad[k];negative.append(bad)
for k,vs in {"id":[None,42,"01","18446744073709551616"],"name":[None,42],"icon":[False],"description":[1],"home_header":[1],"splash":[1],"discovery_splash":[1],
"features":[None,[1],["UNKNOWN"],["BANNER","BANNER"]],"approximate_member_count":[True,1.0,2147483648,-2147483649],"approximate_presence_count":[None,False],
"emojis":[None,[{}],[emoji,emoji],[dict(emoji,roles=["01"])],[dict(emoji,user=None)],[dict(emoji,user=dict(user,flags=9007199254740992))]],
"stickers":[None,[{}],[sticker,sticker],[dict(sticker,guild_id="43")],[dict(sticker,type=1)],[dict(sticker,user={})]]}.items():negative.extend(dict(base,**{k:v}) for v in vs)
malformed=dict(common,kind="malformed",response=None)
for obj in negative:
    assert decode(obj) is None,obj
    assert facade(obj)==malformed,obj
assert facade(dict(base,id="43"))==malformed
assert facade({"code":50001,"message":"synthetic"},403)==dict(common,kind="stop",code=50001,response=None)
assert run(a.consumer,"request")=={"method":"GET","path":"/api/v10/guilds/42/preview"}
assert run(a.binary,"guild-preview-demo")==dict(common,response=project(base))
for sid in ("0","42","18446744073709551615"):
    assert run(a.binary,"guild-preview-request",sid)=={"method":"GET","path":f"/api/v10/guilds/{sid}/preview"}
for sid in ("","01","-1","42/3","42?x=2","18446744073709551616"):
    assert run(a.binary,"guild-preview-request",sid) is None
wire=json.dumps(dict(base,emojis=[emoji]),separators=(',',':'))
raw=[wire.replace('"id":"42"','"id":"42","id":"43"'),wire.replace('"name":"fixture"','"name":"fixture","name":"other"'),wire[:-1],wire.replace('"fixture"','"\\ud800"'),wire.replace('"fixture"','"'+"x"*65536+'"')]
for b in raw:assert run(a.binary,"guild-preview-response",wire=b,allow_error=True) is None
print(f"Preview decoder {len(good)}/{len(good)} exact {len(negative)}/{len(negative)} invalid; independent consumer {len(good)}/{len(good)} exact {len(negative)+2}/{len(negative)+2} negatives; request 4/4 exact 6/6 invalid; raw 5/5; synthetic demo 1/1")
