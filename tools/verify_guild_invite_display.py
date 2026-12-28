"""Independent authored ordinary public Guild Invite display oracle, no actual lookup."""
import argparse,datetime,json,re,subprocess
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
def decode(obj):return run(a.binary,"guild-invite-display-response",wire=wire(obj))
def facade(obj,mode="none",status=200,extra=(),retry_ms=0):
    return run(a.consumer,mode,*extra,wire=wire(dict(status=status,retry_after_ms=retry_ms,body=wire(obj))))
guild=dict(id="42",name="Fixture guild",icon=None,description=None,splash=None,banner=None)
channel=dict(id="43",type=0,name="fixture")
base=dict(type=0,code="FixtureInvite42",guild=guild,channel=None,expires_at=None)
def instant(s):
    if s is None:return None
    m=re.fullmatch(r"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(?:\.(\d{1,9}))?(Z|[+-]\d{2}:\d{2})",s)
    assert m,s
    d=datetime.datetime.fromisoformat(m[1]+("+00:00" if m[3]=="Z" else m[3]))
    delta=d-datetime.datetime(1970,1,1,tzinfo=datetime.timezone.utc)
    return dict(utc_seconds=delta.days*86400+delta.seconds,nanoseconds=int((m[2] or "").ljust(9,"0")))
def project(obj):
    ch=obj["channel"]
    # Deliberately excludes invite code, inviter and all target/role metadata.
    return dict(type=0,guild={k:obj["guild"][k] for k in guild},guild_id=obj.get("guild_id"),
                channel=None if ch is None else {k:ch[k] for k in channel},
                expires_at=obj["expires_at"],expires_instant=instant(obj["expires_at"]),
                approximate_member_count=obj.get("approximate_member_count"),
                approximate_presence_count=obj.get("approximate_presence_count"),
                approximate_member_count_present="approximate_member_count" in obj,
                approximate_presence_count_present="approximate_presence_count" in obj)
common={"kind":"ok","code":0,"retry_after_ms":0,"global":False}
malformed=dict(common,kind="malformed",response=None)
good=[base,dict(base,guild_id="42"),dict(base,guild=dict(guild,id="18446744073709551615"),guild_id="18446744073709551615"),
      dict(base,guild=dict(guild,name="😀"*100,icon="hash",description="",splash="hash",banner="hash")),
      dict(base,guild=dict(guild,name="ab")),
      dict(base,channel=dict(channel,name=None)),dict(base,channel=dict(channel,name="😀"*100)),
      dict(base,channel=dict(channel,id="18446744073709551615")),
      dict(base,expires_at="1970-01-01T01:00:00.000000001+01:00"),
      dict(base,expires_at="1969-12-31T23:59:59.999999999Z"),
      dict(base,expires_at="2000-02-29T12:00:00+05:30"),
      dict(base,expires_at="0001-01-01T00:00:00Z"),
      dict(base,expires_at="9999-12-31T23:59:59.999999999Z"),
      dict(base,approximate_member_count=None,approximate_presence_count=None),
      dict(base,approximate_member_count=0,approximate_presence_count=0),
      dict(base,approximate_member_count=2147483647,approximate_presence_count=2147483647),
      dict(base,approximate_member_count=1,approximate_presence_count=2),
      dict(base,flags=0,roles=[]),dict(base,roles=None),
      # A fictional inviter and other unprojected display object properties
      # are not decoded or returned. No real identifiers are present.
      dict(base,inviter={},guild=dict(guild,features=[],extra={"fixture":True}))]
good.extend(dict(base,channel=dict(channel,type=t)) for t in (0,2,4,5,13,14,15,16))
good.extend(dict(base,code=c) for c in ("a","0","A_-0","x"*128))
for obj in good:
    r=decode(obj)
    assert r==project(obj) and "code" not in r and "inviter" not in r,("decode",obj)
    if obj["code"]==base["code"]: assert facade(obj)==dict(common,response=project(obj)),("facade",obj)
negative=[{},[],None,True]
for k in base:
    bad=dict(base);del bad[k];negative.append(bad)
for k,vs in {
    "type":[None,True,0.0,1,2,-1,3],
    "code":[None,42,"","a/b","a?b","a#b","a%2fb","../a","a.b","x"*129,"😀","a b"],
    "guild":[None,True,{},[],42],
    "guild_id":[None,42,"01","43","18446744073709551616"],
    "channel":[True,{},[],42],
    "expires_at":[True,42,"1970-01-01","1970-01-01T00:00:00","1900-02-29T00:00:00Z","1970-01-01T00:00:60Z","1970-01-01T00:00:00-00:00","1970-01-01T00:00:00.1234567890Z","0000-01-01T00:00:00Z"],
    "approximate_member_count":[True,0.0,-1,2147483648,"1"],
    "approximate_presence_count":[True,0.0,-1,2147483648,"1"],
    "flags":[None,True,0.0,1,2,-1],
    "roles":[{},True,[{}],[None]],
    "target_type":[1,None],"target_user":[{},None],"target_application":[{},None],
    "guild_scheduled_event":[{},None],"target_channel_id":["43",None],"target_message_id":["43",None],"stage_instance":[{},None],
}.items():
    negative.extend(dict(base,**{k:v}) for v in vs)
for k in guild:
    bad=dict(guild);del bad[k];negative.append(dict(base,guild=bad))
for k,vs in {"id":[None,42,"01","18446744073709551616"],"name":[None,True,"","x","x"*101,"fixture "],
             "icon":[True,42],"description":[True,42],"splash":[True,42],"banner":[True,42]}.items():
    negative.extend(dict(base,guild=dict(guild,**{k:v})) for v in vs)
for k in channel:
    bad=dict(channel);del bad[k];negative.append(dict(base,channel=bad))
for k,vs in {"id":[None,43,"01","18446744073709551616"],
             "type":[None,True,0.0,1,3,10,11,12,17,-1],"name":[False,42,"","x"*101],
             "recipients":[[],None],"member":[{},None],"thread_metadata":[{},None]}.items():
    negative.extend(dict(base,channel=dict(channel,**{k:v})) for v in vs)
for obj in negative:
    assert decode(obj) is None,("bad decode",str(obj)[:1000])
    assert facade(obj)==malformed,("bad facade",str(obj)[:1000])
for mismatch in ("fixtureInvite42","Other42","FixtureInvite42_"):
    assert facade(dict(base,code=mismatch))==malformed
count_good=[dict(base,approximate_member_count=0,approximate_presence_count=0),
            dict(base,approximate_member_count=2147483647,approximate_presence_count=2147483647),
            dict(base,approximate_member_count=1,approximate_presence_count=2)]
count_bad=[base,dict(base,approximate_member_count=1),dict(base,approximate_presence_count=1),
           dict(base,approximate_member_count=None,approximate_presence_count=1),
           dict(base,approximate_member_count=1,approximate_presence_count=None),
           dict(base,approximate_member_count=None,approximate_presence_count=None)]
for obj in count_good:assert facade(obj,"true")==dict(common,response=project(obj))
for obj in count_bad:assert facade(obj,"true")==malformed
for obj in count_good+count_bad:assert facade(obj,"false")==dict(common,response=project(obj))
for mode in ("none","false","true"):
    assert facade({"code":10006,"message":"synthetic"},mode,status=404)==dict(common,kind="stop",code=10006,response=None)
    assert facade({"retry_after":1,"global":False,"message":"synthetic"},mode,status=429,retry_ms=2000)==dict(common,kind="defer",code=429,retry_after_ms=2000,response=None)
    assert facade(base,mode,extra=("unsupported",))==dict(common,kind="unsupported_version",code=9,response=None)
    assert facade(base,mode,extra=("invalid",))==dict(common,kind="invalid_id",response=None)
codes=("a","0","A_-0","FixtureInvite42","x"*128)
bad_codes=["","/","a/b","a?b","a#b","a%2fb","../a","a.b","x"*129,"😀","a b","a\n","https://example.invalid","\\x"]
for mode,suffix in (("none",""),("true","?with_counts=true"),("false","?with_counts=false")):
    assert run(a.consumer,mode,"request")==dict(method="GET",path="/api/v10/invites/FixtureInvite42"+suffix)
    for code in codes:assert run(a.binary,"guild-invite-display-request",code,mode)==dict(method="GET",path="/api/v10/invites/"+code+suffix)
    for code in bad_codes:assert run(a.binary,"guild-invite-display-request",code,mode) is None
for mode in ("TRUE","0","null","true&x=1"):
    assert run(a.binary,"guild-invite-display-request","FixtureInvite42",mode) is None
raw=json.dumps(base,separators=(',',':'))
bodies=[raw.replace('"code":"FixtureInvite42"','"code":"FixtureInvite42","code":"Other"'),
        raw.replace('"id":"42"','"id":"42","id":"43"'),
        raw.replace('"name":"Fixture guild"','"name":"Fixture guild","extra":{"x":1,"x":2}'),
        raw[:-1],raw.replace('"Fixture guild"','"\\ud800"'),raw.replace('"Fixture guild"','"'+"x"*65536+'"'),
        raw.replace('"name":"Fixture guild"','"name":"Fixture guild","extra":'+'['*17+'0'+']'*17),
        raw.replace('"name":"Fixture guild"','"name":"Fixture guild","extra":'+json.dumps(list(range(129))))]
for b in bodies:assert run(a.binary,"guild-invite-display-response",wire=b,allow_error=True) is None
assert run(a.binary,"guild-invite-display-demo","FixtureInvite42","none")==dict(common,response=project(base))
assert run(a.binary,"guild-invite-display-demo","FixtureInvite42","false")==dict(common,response=project(base))
assert run(a.binary,"guild-invite-display-demo","FixtureInvite42","true")==dict(common,response=project(dict(base,approximate_member_count=42,approximate_presence_count=7)))
assert run(a.binary,"guild-invite-display-demo","fixtureInvite42","none")==malformed
print(f"Guild Invite display decoder {len(good)}/{len(good)} exact, {len(negative)}/{len(negative)} invalid; independent facade {len(good)-4}/{len(good)-4} exact, {len(negative)+3}/{len(negative)+3} malformed; counts true {len(count_good)}/{len(count_good)} exact, {len(count_bad)}/{len(count_bad)} refused, false {len(count_good)+len(count_bad)}/{len(count_good)+len(count_bad)} exact; 12/12 error/version/id outcomes, request 18/18 exact 46/46 invalid, raw {len(bodies)}/{len(bodies)}, 4/4 demos")
