"""Independent authored fixture oracle for ordinary guild-channel HTTP metadata."""
import argparse, json, subprocess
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
def decode(obj):return run(a.binary,"guild-channel-core-response",wire=json.dumps(obj,ensure_ascii=False))
def listing(obj,guild="42"):return run(a.binary,"guild-channel-cores-response",guild,wire=json.dumps(obj,ensure_ascii=False))
def facade(obj,mode="single",status=200,extra=(),retry_ms=0):
    return run(a.consumer,mode,*extra,wire=json.dumps(dict(status=status,retry_after_ms=retry_ms,body=json.dumps(obj,ensure_ascii=False)),ensure_ascii=False))
base=dict(id="43",guild_id="42",type=0,name="fixture",position=0,flags=0)
optional=("parent_id","topic","nsfw","rate_limit_per_user","bitrate","user_limit","rtc_region","video_quality_mode","default_auto_archive_duration","default_thread_rate_limit_per_user","default_sort_order","default_forum_layout")
nullable=("parent_id","topic","rtc_region","default_sort_order")
def project(obj):
    out={k:obj.get(k) for k in tuple(base)+optional}
    return dict(channel=out,**{k+"_present":k in obj for k in nullable})
def project_list(obj):
    return dict(items=None if obj is None else [project(i) for i in obj])
common=dict(kind="ok",code=0,retry_after_ms=0,global_=False)
common["global"]=common.pop("global_")
malformed=dict(common,kind="malformed",response=None)
good=[dict(base,type=t) for t in (0,2,4,5,13,14,15,16)]
good.extend([
    dict(base,position=-2147483648),dict(base,position=2147483647),
    dict(base,id="18446744073709551615",guild_id="18446744073709551615"),
    dict(base,name="😀"*100),dict(base,name="x"),
    dict(base,topic="😀"*1024),dict(base,type=15,topic="😀"*4096),
    dict(base,type=16,topic="x"*4096),
    dict(base,**{k:None for k in nullable}),
    dict(base,parent_id="44",topic="",nsfw=False,rate_limit_per_user=0),
    dict(base,type=2,rtc_region="fixture",bitrate=64000,user_limit=0,video_quality_mode=1),
    dict(base,type=13,rtc_region=None,bitrate=128000,user_limit=10,video_quality_mode=2),
    dict(base,type=15,default_auto_archive_duration=60,default_sort_order=0,default_forum_layout=0,default_thread_rate_limit_per_user=21600),
    dict(base,type=16,default_auto_archive_duration=10080,default_sort_order=1,default_forum_layout=2),
    dict(base,flags=131071),dict(base,flags=2097152),
    dict(base,flags=131072*2+16),dict(base,rate_limit_per_user=21600),
    dict(base,default_auto_archive_duration=1440),dict(base,default_auto_archive_duration=4320),
    # Unprojected opaque fields are not returned, evaluated or acted on.
    dict(base,permission_overwrites=[],permissions="0",available_tags=[],extra={"fixture":True}),
])
good.append({k:v for k,v in base.items() if k!="flags"})
for obj in good:
    assert decode(obj)==project(obj),("decode",obj)
    if obj["id"]=="43": assert facade(obj)==dict(common,response=project(obj)),("facade",obj)
negative=[{},[],None,True]
for k in base:
    if k=="flags": continue
    bad=dict(base);del bad[k];negative.append(bad)
for k,vs in {
    "id":[None,43,"01","-1","18446744073709551616"],
    "guild_id":[None,42,"01","-1","18446744073709551616"],
    "type":[None,True,0.0,1,3,6,9,10,11,12,17,-1,2147483648],
    "name":[None,False,"","x"*101,"😀"*101],
    "position":[None,False,1.0,2147483648,-2147483649],
    "flags":[None,False,1.0,-1,2147483648,131072,131073,393216],
    "parent_id":[42,"01",""],
    "topic":[False,42,"x"*1025],
    "nsfw":[None,"false",0],
    "rate_limit_per_user":[None,False,-1,21601,0.0],
    "default_thread_rate_limit_per_user":[None,False,-1,21601],
    "bitrate":[None,False,-1,2147483648],
    "user_limit":[None,False,-1,2147483648],
    "rtc_region":[False,42],
    "video_quality_mode":[None,0,3,True,1.0],
    "default_auto_archive_duration":[None,0,59,61,10081,True],
    "default_sort_order":[2,-1,True,1.0],
    "default_forum_layout":[None,3,-1,True],
    "recipients":[[]],"thread_metadata":[{}],"member":[{}],"managed":[False],"owner_id":["42"],"application_id":[None],
}.items():
    negative.extend(dict(base,**{k:v}) for v in vs)
negative.append(dict(base,type=15,topic="😀"*4097))
negative.append(dict(base,type=16,topic="x"*4097))
for obj in negative:
    assert decode(obj) is None,("bad decode",str(obj)[:1000])
    assert facade(obj)==malformed,("bad facade",str(obj)[:1000])
assert facade(dict(base,id="44"))==malformed
# List shape, canonical IDs, identity checks, duplicates, and nullable vs empty.
lists=[None,[],[base],[base,dict(base,id="44",type=16,topic="fixture")],
       [dict(base,id=str(i+100)) for i in range(128)]]
for obj in lists:
    assert listing(obj)==project_list(obj)
    assert facade(obj,"list")==dict(common,response=project_list(obj))
bad_lists=[{},True,1,"[]",[None],[{}],[base,base],[dict(base,guild_id="44")],
           [dict(base,type=11)],[dict(base,type=3)],[dict(base,flags=131072)],
           [dict(base,id=str(i+100)) for i in range(129)]]
for obj in bad_lists:
    assert listing(obj) is None
    assert facade(obj,"list")==malformed
assert listing([base],"042") is None
assert listing(None,"42/43") is None
for mode in ("single","list"):
    assert facade({"code":50001,"message":"synthetic"},mode,403)==dict(common,kind="stop",code=50001,response=None)
    assert facade({"retry_after":1,"global":False,"message":"synthetic"},mode,429,retry_ms=2000)==dict(common,kind="defer",code=429,retry_after_ms=2000,response=None)
    assert facade(base,mode,extra=("unsupported",))==dict(common,kind="unsupported_version",code=9,response=None)
    assert facade(base,mode,extra=("invalid",))==dict(common,kind="invalid_id",response=None)
for mode,native,path in (("single-request","guild-channel-core-request","channels/{id}"),("list-request","guild-channel-cores-request","guilds/{id}/channels")):
    chosen="43" if mode=="single-request" else "42"
    assert run(a.consumer,mode)==dict(method="GET",path="/api/v10/"+path.format(id=chosen))
    for sid in ("0","42","18446744073709551615"):
        assert run(a.binary,native,sid)==dict(method="GET",path="/api/v10/"+path.format(id=sid))
    for sid in ("","01","-1","42/3","42?x=2","18446744073709551616"):
        assert run(a.binary,native,sid) is None
wire=json.dumps(base,separators=(',',':'))
raw=[wire.replace('"id":"43"','"id":"43","id":"44"'),
     wire.replace('"name":"fixture"','"name":"fixture","name":"other"'),
     wire.replace('"name":"fixture"','"name":"fixture","extra":{"x":1,"x":2}'),
     wire[:-1],wire.replace('"fixture"','"\\ud800"'),wire.replace('"fixture"','"'+"x"*65536+'"'),
     wire.replace('"name":"fixture"','"name":"fixture","extra":'+'['*17+'0'+']'*17),
     wire.replace('"name":"fixture"','"name":"fixture","extra":'+json.dumps(list(range(129))))]
for b in raw:
    assert run(a.binary,"guild-channel-core-response",wire=b,allow_error=True) is None
fixture=dict(base,parent_id=None)
assert run(a.binary,"guild-channel-core-demo","43")==dict(common,response=project(fixture))
assert run(a.binary,"guild-channel-cores-demo","42")==dict(common,response=project_list([fixture]))
assert run(a.binary,"guild-channel-core-demo","44")==malformed
assert run(a.binary,"guild-channel-cores-demo","44")==malformed
print(f"Guild channel core decoder {len(good)}/{len(good)} exact, {len(negative)}/{len(negative)} invalid; independent single {len(good)-1}/{len(good)-1} exact, {len(negative)+1}/{len(negative)+1} malformed; nullable list {len(lists)}/{len(lists)} exact, {len(bad_lists)+2}/{len(bad_lists)+2} decoder invalid, {len(bad_lists)}/{len(bad_lists)} facade malformed; 8/8 error/version/id outcomes, request 8/8 exact 12/12 invalid, raw {len(raw)}/{len(raw)}, 4/4 demos")
