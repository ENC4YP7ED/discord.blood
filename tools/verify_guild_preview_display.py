"""Independent synthetic Guild Preview scalar display/provenance fixture oracle."""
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
def wire(obj): return json.dumps(obj,ensure_ascii=False)
base=dict(id="42",name="Synthetic preview",icon=None,description=None,splash=None,
          discovery_splash=None,features=[],approximate_member_count=10,approximate_presence_count=2,emojis=[],stickers=[])
# Independent manually assembled pinned official-docs/pinned standard name sets.
common_set=set("""
 ANIMATED_BANNER ANIMATED_ICON APPLICATION_COMMAND_PERMISSIONS_V2 AUTO_MODERATION
 BANNER COMMUNITY CREATOR_MONETIZABLE_PROVISIONAL CREATOR_STORE_PAGE
 DEVELOPER_SUPPORT_SERVER DISCOVERABLE FEATURABLE INVITES_DISABLED INVITE_SPLASH
 MEMBER_VERIFICATION_GATE_ENABLED MORE_STICKERS NEWS PARTNERED PREVIEW_ENABLED
 RAID_ALERTS_DISABLED PRUNE_REQUIRES_ADMIN ROLE_ICONS ROLE_SUBSCRIPTIONS_AVAILABLE_FOR_PURCHASE
 ROLE_SUBSCRIPTIONS_ENABLED TICKETED_EVENTS_ENABLED VANITY_URL VERIFIED VIP_REGIONS WELCOME_SCREEN_ENABLED
""".split())
docs_set={"ENHANCED_ROLE_COLORS","GUILD_TAGS","GUESTS_ENABLED","MORE_SOUNDBOARD","SOUNDBOARD"}
spec_set={"OFFICIAL_GAME_GUILD"}
assert len(common_set)==28 and len(docs_set)==5 and len(spec_set)==1
assert len(common_set|docs_set|spec_set)==34
fields=("id","name","icon","description","home_header","splash","discovery_splash","features",
        "approximate_member_count","approximate_presence_count")
def project(obj):
    labels=obj["features"]
    return dict(display={k:obj.get(k) for k in fields},home_header_present="home_header" in obj,
      common_features=[x for x in labels if x in common_set],
      docs_only_features=[x for x in labels if x in docs_set],
      spec_only_features=[x for x in labels if x in spec_set],
      unrecognized_features=[x for x in labels if x not in common_set|docs_set|spec_set])
def decode(obj):return run(a.binary,"guild-preview-display-response",wire=wire(obj))
def facade(obj,status=200,extra=(),retry_ms=0):
    return run(a.consumer,*extra,wire=wire(dict(status=status,retry_after_ms=retry_ms,body=wire(obj))))
ok={"kind":"ok","code":0,"retry_after_ms":0,"global":False}
bad=dict(ok,kind="malformed",response=None)
known=sorted(common_set|docs_set|spec_set)
good=[base,dict(base,home_header=None),dict(base,home_header="header-fixture"),
      dict(base,icon="icon-fixture",description="display",splash="splash",discovery_splash="discovery"),
      dict(base,name="AB"),dict(base,name="😀"*100),dict(base,approximate_member_count=0,approximate_presence_count=0),
      dict(base,approximate_member_count=2147483647,approximate_presence_count=2147483647),
      dict(base,features=known),dict(base,features=list(reversed(known))),
      dict(base,features=["MORE_EMOJI","FUTURE_DISPLAY_LABEL","A","A"+"0"*63]),
      dict(base,features=["GUILD_TAGS","ANIMATED_ICON","MORE_EMOJI","OFFICIAL_GAME_GUILD"]),
      dict(base,features=["FIXTURE_"+str(i) for i in range(128)]),
      dict(base,emojis=[{}],stickers=[{}]),
      dict(base,emojis=[{"fixture":"not projected"}],stickers=[{"other_fixture":True}]),
      dict(base,emojis=[{}]*128,stickers=[{}]*128),
      dict(base,id="18446744073709551615"),dict(base,id="0"),dict(base,extra={"fixture":True})]
good += [dict(base,features=[x]) for x in known]
for obj in good:
    assert decode(obj)==project(obj),("decode",str(obj)[:1000])
    if obj["id"]=="42": assert facade(obj)==dict(ok,response=project(obj)),("facade",obj)
assert decode(base)==decode(dict(base,emojis=[{"fixture":"not projected"}],stickers=[{"different_fixture":True}]))
# Preserve the legacy strict pinned shape. It rejects doc-only, unknown and
# missing-home_header cases; the additive projection does not replace it.
legacy=[dict(base,home_header=None,features=[x]) for x in sorted(common_set|spec_set)]
legacy.append(dict(base,home_header=None,features=sorted(common_set|spec_set)))
legacy.append(dict(base,home_header="header-fixture",features=[]))
for obj in legacy:
    expected=dict(preview={k:obj.get(k) for k in fields+("emojis","stickers")},
      emoji_user_presence=[],sticker_user_presence=[])
    assert run(a.binary,"guild-preview-response",wire=wire(obj))==expected,("legacy positive",obj)
legacy_reject=[base,dict(base,home_header=None,features=["MORE_EMOJI"])]
legacy_reject += [dict(base,home_header=None,features=[x]) for x in sorted(docs_set)]
for obj in legacy_reject:
    assert run(a.binary,"guild-preview-response",wire=wire(obj)) is None
    assert decode(obj)==project(obj)
negative=[{},[],None,True]
for k in base:
    b=dict(base);del b[k];negative.append(b)
for key,values in {
 "id":[None,True,42,"","042","18446744073709551616","42/43"],
 "name":[None,True,1,"","x","x"*101,"😀"*101," leading","trailing ","line\nfeed"],
 "icon":[False,42,[],{}],"description":[False,42,[],{}],
 "home_header":[False,42,[],{}],"splash":[False,42,[],{}],"discovery_splash":[False,42,[],{}],
 "approximate_member_count":[None,True,-1,2147483648,1.5,"1"],
 "approximate_presence_count":[None,True,-1,2147483648,1.5,"1"],
 "features":[None,True,{},"ANIMATED_ICON",[None],[42],[""],["a"],["1A"],["A B"],["ÄA"],["A-1"],
             ["A"*65],["GUILD_TAGS","GUILD_TAGS"],["UNKNOWN","UNKNOWN"],["X"+str(i) for i in range(129)]],
 "emojis":[None,True,1,{},[None],[True],[1],[[]],[{}]*129],
 "stickers":[None,True,1,{},[None],[True],[1],[[]],[{}]*129]
}.items():negative += [dict(base,**{key:x}) for x in values]
for obj in negative:
    assert decode(obj) is None,("bad decode",str(obj)[:1000])
    assert facade(obj)==bad,("bad facade",str(obj)[:1000])
assert facade(dict(base,id="43"))==bad
assert facade({"code":50001,"message":"synthetic"},status=403)==dict(ok,kind="stop",code=50001,response=None)
assert facade({"retry_after":1,"global":False,"message":"synthetic"},status=429,retry_ms=2000)==dict(ok,kind="defer",code=429,retry_after_ms=2000,response=None)
assert facade(base,extra=("unsupported",))==dict(ok,kind="unsupported_version",code=9,response=None)
assert facade(base,extra=("invalid",))==dict(ok,kind="invalid_id",response=None)
assert run(a.consumer,"request")==dict(method="GET",path="/api/v10/guilds/42/preview")
raw=json.dumps(base,separators=(',',':'),ensure_ascii=False)
bodies=[raw.replace('"id":"42"','"id":"42","id":"43"'),raw.replace('"features":[]','"features":[],"features":[]'),
        raw.replace('"emojis":[]','"emojis":[{"x":1,"x":2}]'),raw[:-1],
        raw.replace('"Synthetic preview"','"\\ud800"'),raw.replace('"Synthetic preview"','"'+"x"*65536+'"'),
        raw.replace('"emojis":[]','"emojis":[{"x":'+'['*17+'0'+']'*17+'}]'),
        raw.replace('"emojis":[]','"emojis":[{"x":'+json.dumps(list(range(129)))+'}]')]
for b in bodies: assert run(a.binary,"guild-preview-display-response",wire=b,allow_error=True) is None
fixture=dict(base,features=["ANIMATED_ICON","GUILD_TAGS","OFFICIAL_GAME_GUILD","FUTURE_DISPLAY_LABEL"])
assert run(a.binary,"guild-preview-display-demo","42")==dict(ok,response=project(fixture))
assert run(a.binary,"guild-preview-display-demo","43")==bad
assert run(a.binary,"guild-preview-display-demo","99")==dict(ok,kind="stop",code=50001,response=None)
print(f"Guild Preview display decoder {len(good)}/{len(good)} exact, {len(negative)}/{len(negative)} invalid; independent facade {len(good)-2}/{len(good)-2} exact, {len(negative)+1}/{len(negative)+1} malformed; source labels common 28/28, docs-only 5/5, spec-only 1/1; legacy {len(legacy)}/{len(legacy)} exact, {len(legacy_reject)}/{len(legacy_reject)} preserved strict rejects; nested unprojected parity 1/1, error/version/id 4/4, unchanged route 1/1, raw {len(bodies)}/{len(bodies)}, demos 3/3")
