"""Independent authored public-template metadata projection oracle, offline only."""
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
def decode(obj):return run(a.binary,"guild-template-core-response",wire=wire(obj))
def facade(obj,status=200,extra=(),retry_ms=0):
    return run(a.consumer,*extra,wire=wire(dict(status=status,retry_after_ms=retry_ms,body=wire(obj))))
snapshot=dict(name="Fixture guild",description=None,preferred_locale="en-US",icon_hash=None)
base=dict(code="Fixture42",name="Fixture",description=None,usage_count=0,created_at="1970-01-01T00:00:00Z",updated_at="1970-01-01T00:01:00Z",source_guild_id="42",is_dirty=None,serialized_source_guild=snapshot)
outer=("code","name","description","usage_count","created_at","updated_at","source_guild_id","is_dirty")
snap_keys=("name","description","preferred_locale","icon_hash")
def instant(s):
    # Independent integer civil-time oracle, no float rounding.
    m=re.fullmatch(r"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(?:\.(\d{1,9}))?(Z|[+-]\d{2}:\d{2})",s)
    assert m,s
    d=datetime.datetime.fromisoformat(m[1]+("+00:00" if m[3]=="Z" else m[3]))
    delta=d-datetime.datetime(1970,1,1,tzinfo=datetime.timezone.utc)
    return dict(utc_seconds=delta.days*86400+delta.seconds,nanoseconds=int((m[2] or "").ljust(9,"0")))
def project(obj):
    s=obj["serialized_source_guild"]
    return dict(template={k:obj[k] for k in outer},snapshot={k:s.get(k) for k in snap_keys},
                snapshot_icon_hash_present="icon_hash" in s,created_instant=instant(obj["created_at"]),updated_instant=instant(obj["updated_at"]))
common={"kind":"ok","code":0,"retry_after_ms":0,"global":False}
malformed=dict(common,kind="malformed",response=None)
good=[base,dict(base,description="",is_dirty=False),dict(base,description="😀"*120,is_dirty=True),
      dict(base,name="x"),dict(base,name="😀"*100),dict(base,usage_count=2147483647),
      dict(base,source_guild_id="18446744073709551615"),
      dict(base,serialized_source_guild={k:v for k,v in snapshot.items() if k!="icon_hash"}),
      dict(base,serialized_source_guild=dict(snapshot,description="",icon_hash="hash",preferred_locale="ar")),
      dict(base,serialized_source_guild=dict(snapshot,name="😀"*100,preferred_locale="he")),
      dict(base,serialized_source_guild=dict(snapshot,description="fixture",preferred_locale="de")),
      # Unprojected fictional creator/snapshot fields are not exposed or evaluated.
      dict(base,creator_id="43",creator={},serialized_source_guild=dict(snapshot,roles=[],channels=[],extra={"fixture":True})),
      dict(base,created_at="1970-01-01T01:00:00+01:00",updated_at="1969-12-31T23:00:00-01:00"),
      dict(base,created_at="1970-01-01T00:00:00.000000001Z",updated_at="1970-01-01T00:00:00.000000002Z"),
      dict(base,created_at="1900-02-28T23:59:59Z",updated_at="1900-03-01T00:00:00Z"),
      dict(base,created_at="2000-02-29T12:00:00+05:30",updated_at="2000-02-29T06:30:01.123456789Z"),
      dict(base,created_at="0001-01-01T00:00:00Z",updated_at="9999-12-31T23:59:59.999999999Z")]
for code in ("a","0","A_-0","x"*128):
    good.append(dict(base,code=code))
for obj in good:
    assert decode(obj)==project(obj),("decode",obj)
    if obj["code"]==base["code"]: assert facade(obj)==dict(common,response=project(obj)),("facade",obj)
negative=[{},[],None,True]
for k in base:
    bad=dict(base);del bad[k];negative.append(bad)
for k,vs in {
    "code":[None,42,"","a/b","a?b","a#b","a%2fb","../a","a.b","x"*129,"😀","a b","a\n"],
    "name":[None,True,"","x"*101,"😀"*101],
    "description":[False,42,"x"*121,"😀"*121],
    "usage_count":[None,False,0.0,-1,2147483648,"1"],
    "source_guild_id":[None,42,"01","-1","18446744073709551616"],
    "is_dirty":[0,1,"false",[]],
    "created_at":[None,True,42,"1970-01-01","1970-01-01T00:00:00","1900-02-29T00:00:00Z","1970-01-01T00:00:60Z","1970-01-01T00:00:00-00:00","1970-01-01T00:01:00.000000001Z","1970-01-01T00:00:00.1234567890Z","0000-01-01T00:00:00Z"],
    "updated_at":[None,True,42,"1970-01-01T00:00:00+24:00","1969-12-31T23:59:59.999999999Z","1970-01-01T00:59:59.999999999+01:00"],
    "serialized_source_guild":[None,True,{},[],42],
}.items():
    negative.extend(dict(base,**{k:v}) for v in vs)
for k in ("name","description","preferred_locale"):
    bad=dict(snapshot);del bad[k];negative.append(dict(base,serialized_source_guild=bad))
for k,vs in {
    "name":[None,True,"","x","x"*101,"abc "," abc","a\tb"],
    "description":[True,42],
    "preferred_locale":[None,True,"en-us","und","invalid"],
    "icon_hash":[False,42],
}.items():
    negative.extend(dict(base,serialized_source_guild=dict(snapshot,**{k:v})) for v in vs)
for obj in negative:
    assert decode(obj) is None,("bad decode",str(obj)[:1000])
    assert facade(obj)==malformed,("bad facade",str(obj)[:1000])
for mismatch in ("fixture42","Other42","Fixture42_"):
    assert facade(dict(base,code=mismatch))==malformed
assert facade({"code":10057,"message":"synthetic"},404)==dict(common,kind="stop",code=10057,response=None)
assert facade({"code":50001,"message":"synthetic"},403)==dict(common,kind="stop",code=50001,response=None)
assert facade({"retry_after":1,"global":False,"message":"synthetic"},429,retry_ms=2000)==dict(common,kind="defer",code=429,retry_after_ms=2000,response=None)
assert facade(base,extra=("unsupported",))==dict(common,kind="unsupported_version",code=9,response=None)
assert facade(base,extra=("invalid",))==dict(common,kind="invalid_id",response=None)
assert run(a.consumer,"request")==dict(method="GET",path="/api/v10/guilds/templates/Fixture42")
for code in ("a","0","A_-0","Fixture42","x"*128):
    assert run(a.binary,"guild-template-core-request",code)==dict(method="GET",path="/api/v10/guilds/templates/"+code)
bad_codes=["","/","a/b","a?b","a#b","a%2fb","../a","a.b","x"*129,"😀","a b","a\n","https://example.invalid","\\x"]
for code in bad_codes:assert run(a.binary,"guild-template-core-request",code) is None
raw=json.dumps(base,separators=(',',':'))
bodies=[raw.replace('"code":"Fixture42"','"code":"Fixture42","code":"Other"'),
        raw.replace('"name":"Fixture guild"','"name":"Fixture guild","name":"Other"'),
        raw.replace('"preferred_locale":"en-US"','"preferred_locale":"en-US","extra":{"x":1,"x":2}'),
        raw[:-1],raw.replace('"Fixture"','"\\ud800"'),raw.replace('"Fixture"','"'+"x"*65536+'"'),
        raw.replace('"name":"Fixture"','"name":"Fixture","extra":'+'['*17+'0'+']'*17),
        raw.replace('"name":"Fixture"','"name":"Fixture","extra":'+json.dumps(list(range(129))))]
for b in bodies:assert run(a.binary,"guild-template-core-response",wire=b,allow_error=True) is None
assert run(a.binary,"guild-template-core-demo","Fixture42")==dict(common,response=project(base))
assert run(a.binary,"guild-template-core-demo","fixture42")==malformed
assert run(a.binary,"guild-template-core-demo","Missing")==dict(common,kind="stop",code=10057,response=None)
assert run(a.binary,"guild-template-core-demo","a/b")==dict(common,kind="invalid_id",response=None)
print(f"Guild Template core decoder {len(good)}/{len(good)} exact, {len(negative)}/{len(negative)} invalid; independent facade {len(good)-4}/{len(good)-4} exact, {len(negative)+3}/{len(negative)+3} malformed; 5/5 error/version/id outcomes, request 6/6 exact {len(bad_codes)}/{len(bad_codes)} invalid, raw {len(bodies)}/{len(bodies)}, 4/4 demos")
