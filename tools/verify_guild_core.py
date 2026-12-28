"""Independent synthetic Guild core fixture oracle, without remote access."""
import argparse,json,subprocess
p=argparse.ArgumentParser()
p.add_argument('--binary',required=True)
p.add_argument('--consumer',required=True)
a=p.parse_args()
def run(binary,*mode,wire="",allow_error=False):
    r=subprocess.run([binary,*mode],input=wire,text=True,capture_output=True,timeout=4)
    if r.returncode:
        assert allow_error and not r.stdout.strip(),(r.returncode,r.stdout,r.stderr)
        return None
    return json.loads(r.stdout)
def wire(obj):return json.dumps(obj,ensure_ascii=False)
def decode(obj):return run(a.binary,"guild-core-response",wire=wire(obj))
def facade(obj,mode="none",status=200,extra=(),retry_ms=0):
    return run(a.consumer,mode,*extra,wire=wire(dict(status=status,retry_after_ms=retry_ms,body=wire(obj))))
base=dict(id="42",name="fixture",icon=None,description=None,splash=None,banner=None,features=[],preferred_locale="en-US",premium_tier=0,premium_progress_bar_enabled=False,nsfw_level=0)
optional=("discovery_splash","home_header","premium_subscription_count","max_presences","max_members","max_video_channel_users","max_stage_video_channel_users","approximate_member_count","approximate_presence_count")
nullable=("discovery_splash","home_header","max_presences","approximate_member_count","approximate_presence_count")
count_fields=("premium_subscription_count","max_presences","max_members","max_video_channel_users","max_stage_video_channel_users","approximate_member_count","approximate_presence_count")
# Independent transcription of the pinned documented (33) / preview (29) names.
known=set("ANIMATED_BANNER ANIMATED_ICON APPLICATION_COMMAND_PERMISSIONS_V2 AUTO_MODERATION BANNER COMMUNITY CREATOR_MONETIZABLE_PROVISIONAL CREATOR_STORE_PAGE DEVELOPER_SUPPORT_SERVER DISCOVERABLE ENHANCED_ROLE_COLORS FEATURABLE GUILD_TAGS GUESTS_ENABLED INVITES_DISABLED INVITE_SPLASH MEMBER_VERIFICATION_GATE_ENABLED MORE_SOUNDBOARD MORE_STICKERS NEWS PARTNERED PREVIEW_ENABLED PRUNE_REQUIRES_ADMIN RAID_ALERTS_DISABLED ROLE_ICONS ROLE_SUBSCRIPTIONS_AVAILABLE_FOR_PURCHASE ROLE_SUBSCRIPTIONS_ENABLED SOUNDBOARD TICKETED_EVENTS_ENABLED VANITY_URL VERIFIED VIP_REGIONS WELCOME_SCREEN_ENABLED OFFICIAL_GAME_GUILD".split())
locales="ar bg cs da de el en-GB en-US es-419 es-ES fi fr he hi hr hu id it ja ko lt nl no pl pt-BR ro ru sv-SE th tr uk vi zh-CN zh-TW".split()
assert len(known)==34 and len(locales)==34
def project(obj):
    return dict(guild={k:obj.get(k) for k in tuple(base)+optional},unrecognized_features=[x for x in obj["features"] if x not in known],**{k+"_present":k in obj for k in nullable})
common={"kind":"ok","code":0,"retry_after_ms":0,"global":False}
malformed=dict(common,kind="malformed",response=None)
good=[base,dict(base,icon="hash",description="fixture",splash="hash",banner="hash"),
      dict(base,**{k:None for k in nullable}),dict(base,home_header="hash",discovery_splash="hash"),
      dict(base,name="ab"),dict(base,name="😀"*100),dict(base,id="18446744073709551615"),
      dict(base,features=sorted(known)),dict(base,features=["COMMUNITY","COMMERCE","FUTURE_EXAMPLE_1","X"*64,"X_2"]),
      dict(base,features=["X_"+str(i) for i in range(128)]),
      dict(base,**{k:0 for k in count_fields}),dict(base,**{k:2147483647 for k in count_fields}),
      dict(base,approximate_member_count=1,approximate_presence_count=2),
      dict(base,premium_progress_bar_enabled=True),
      # Unprojected fields from a fictional full object are not exposed or evaluated.
      dict(base,owner_id="43",roles=[],emojis=[],stickers=[],incidents_data=None,extra={"fixture":True})]
good.extend(dict(base,preferred_locale=l) for l in locales)
good.extend(dict(base,premium_tier=n,nsfw_level=3-n) for n in range(4))
for obj in good:
    assert decode(obj)==project(obj),("decode",obj)
    if obj["id"]=="42": assert facade(obj)==dict(common,response=project(obj)),("facade",obj)
negative=[{},[],None,True]
for k in base:
    bad=dict(base);del bad[k];negative.append(bad)
for k,vs in {
    "id":[None,42,"01","-1","18446744073709551616"],
    "name":[None,False,"","x","x"*101,"😀"*101," ab","ab ","a\nb","\tfixture","xx\u007f"],
    "icon":[False,42],"description":[False,42],"splash":[False,42],"banner":[False,42],
    "home_header":[False,42],"discovery_splash":[False,42],
    "features":[None,True,"COMMUNITY",[None],[42],[""],["A","A"],["a"],["1_X"],["A B"],["A/B"],["A😀"],["X"*65],["X_"+str(i) for i in range(129)]],
    "preferred_locale":[None,True,"en-us","en","und","invalid"],
    "premium_tier":[None,True,0.0,-1,4,2147483648],
    "nsfw_level":[None,True,0.0,-1,4,2147483648],
    "premium_progress_bar_enabled":[None,0,"true"],
    "owner":[False],"permissions":["0"],"unavailable":[True],
}.items():
    negative.extend(dict(base,**{k:v}) for v in vs)
for k in count_fields:
    bad=[False,0.0,-1,2147483648,"1"]
    if k not in nullable:bad.append(None)
    negative.extend(dict(base,**{k:v}) for v in bad)
for obj in negative:
    assert decode(obj) is None,("bad decode",str(obj)[:1000])
    assert facade(obj)==malformed,("bad facade",str(obj)[:1000])
assert facade(dict(base,id="43"))==malformed
# With-counts true contract: both counts provided by server, no estimates or
# cross-count arithmetic. Other requests may preserve returned optional values.
count_good=[dict(base,approximate_member_count=0,approximate_presence_count=0),
            dict(base,approximate_member_count=2147483647,approximate_presence_count=2147483647),
            dict(base,approximate_member_count=1,approximate_presence_count=2)]
count_bad=[base,dict(base,approximate_member_count=1),dict(base,approximate_presence_count=1),
           dict(base,approximate_member_count=None,approximate_presence_count=1),
           dict(base,approximate_member_count=1,approximate_presence_count=None),
           dict(base,approximate_member_count=None,approximate_presence_count=None)]
for obj in count_good:
    assert facade(obj,"true")==dict(common,response=project(obj))
for obj in count_bad:
    assert facade(obj,"true")==malformed
for obj in count_good+count_bad:
    assert facade(obj,"false")==dict(common,response=project(obj))
for mode in ("none","false","true"):
    assert facade({"code":50001,"message":"synthetic"},mode,403)==dict(common,kind="stop",code=50001,response=None)
    assert facade({"retry_after":1,"global":False,"message":"synthetic"},mode,429,retry_ms=2000)==dict(common,kind="defer",code=429,retry_after_ms=2000,response=None)
    assert facade(base,mode,extra=("unsupported",))==dict(common,kind="unsupported_version",code=9,response=None)
    assert facade(base,mode,extra=("invalid",))==dict(common,kind="invalid_id",response=None)
for mode,suffix in (("none",""),("true","?with_counts=true"),("false","?with_counts=false")):
    assert run(a.consumer,mode,"request")==dict(method="GET",path="/api/v10/guilds/42"+suffix)
    for sid in ("0","42","18446744073709551615"):
        assert run(a.binary,"guild-core-request",sid,mode)==dict(method="GET",path="/api/v10/guilds/"+sid+suffix)
    for sid in ("","01","-1","42/3","42?x=2","18446744073709551616"):
        assert run(a.binary,"guild-core-request",sid,mode) is None
for mode in ("TRUE","0","null","true&x=1"):
    assert run(a.binary,"guild-core-request","42",mode) is None
raw=json.dumps(base,separators=(',',':'))
bodies=[raw.replace('"id":"42"','"id":"42","id":"43"'),raw.replace('"name":"fixture"','"name":"fixture","name":"other"'),
        raw.replace('"name":"fixture"','"name":"fixture","extra":{"x":1,"x":2}'),
        raw[:-1],raw.replace('"fixture"','"\\ud800"'),raw.replace('"fixture"','"'+"x"*65536+'"'),
        raw.replace('"name":"fixture"','"name":"fixture","extra":'+'['*17+'0'+']'*17),
        raw.replace('"name":"fixture"','"name":"fixture","extra":'+json.dumps(list(range(129))))]
for b in bodies:assert run(a.binary,"guild-core-response",wire=b,allow_error=True) is None
assert run(a.binary,"guild-core-demo","42","none")==dict(common,response=project(base))
assert run(a.binary,"guild-core-demo","42","false")==dict(common,response=project(base))
assert run(a.binary,"guild-core-demo","42","true")==dict(common,response=project(dict(base,approximate_member_count=42,approximate_presence_count=7)))
assert run(a.binary,"guild-core-demo","43","none")==malformed
print(f"Guild core decoder {len(good)}/{len(good)} exact, {len(negative)}/{len(negative)} invalid; independent facade {len(good)-1}/{len(good)-1} exact, {len(negative)+1}/{len(negative)+1} malformed; counts true {len(count_good)}/{len(count_good)} exact, {len(count_bad)}/{len(count_bad)} refused, false {len(count_good)+len(count_bad)}/{len(count_good)+len(count_bad)} exact; 12/12 error/version/id outcomes, request 12/12 exact 22/22 invalid, raw {len(bodies)}/{len(bodies)}, 4/4 demos")
