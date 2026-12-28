"""Independent authored passive forum/media display fixture oracle, offline only."""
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
def decode(obj):return run(a.binary,"guild-channel-details-response",wire=wire(obj))
def listing(obj,guild="42"):return run(a.binary,"guild-channel-details-list-response",guild,wire=wire(obj))
def facade(obj,mode="single",status=200,extra=(),retry_ms=0):
    return run(a.consumer,mode,*extra,wire=wire(dict(status=status,retry_after_ms=retry_ms,body=wire(obj))))
base=dict(id="43",guild_id="42",type=15,name="fixture",position=0,flags=0)
optional=("parent_id","topic","nsfw","rate_limit_per_user","bitrate","user_limit","rtc_region","video_quality_mode","default_auto_archive_duration","default_thread_rate_limit_per_user","default_sort_order","default_forum_layout")
nullable=("parent_id","topic","rtc_region","default_sort_order")
tag=dict(id="45",name="label",moderated=True,emoji_id=None,emoji_name="😀")
custom=dict(emoji_id="46",emoji_name=None)
unicode=dict(emoji_id=None,emoji_name="👨‍👩‍👧‍👦")
def core(obj):
    return dict(channel={k:obj.get(k) for k in tuple(base)+optional},**{k+"_present":k in obj for k in nullable})
def project(obj):
    tags=obj.get("available_tags")
    return dict(core=core(obj),available_tags=None if tags is None else [{k:t[k] for k in ("id","name","emoji_id","emoji_name")} for t in tags],
                default_reaction_emoji=None if obj.get("default_reaction_emoji") is None else {k:obj["default_reaction_emoji"][k] for k in ("emoji_id","emoji_name")},
                default_reaction_emoji_present="default_reaction_emoji" in obj)
def project_list(obj):return dict(items=None if obj is None else [project(x) for x in obj])
common={"kind":"ok","code":0,"retry_after_ms":0,"global":False}
malformed=dict(common,kind="malformed",response=None)
good=[base,dict(base,available_tags=[]),dict(base,default_reaction_emoji=None),
      dict(base,available_tags=[tag],default_reaction_emoji=custom),
      dict(base,available_tags=[dict(tag,moderated=False)],default_reaction_emoji=custom),
      dict(base,available_tags=[dict(tag,name="",emoji_name=None)],default_reaction_emoji=unicode),
      dict(base,available_tags=[dict(tag,name="😀"*20,emoji_name="😀"*64)]),
      dict(base,available_tags=[dict(tag,emoji_id="18446744073709551615",emoji_name=None)]),
      dict(base,available_tags=[dict(tag,id="18446744073709551615")]),
      dict(base,type=16,available_tags=[tag],default_reaction_emoji=unicode),
      dict(base,type=16,available_tags=[dict(tag,id=str(i+100),name="") for i in range(20)]),
      dict(base,default_reaction_emoji=dict(custom,extra={"fixture":True})),
      dict(base,available_tags=[dict(tag,extra={"fixture":True})]),
      dict(base,parent_id=None,topic="display",default_sort_order=None),
      {k:v for k,v in base.items() if k!="flags"},
      dict(base,id="18446744073709551615")]
for t in (0,2,4,5,13,14,15,16):
    good.append(dict(base,type=t))
    good.append(dict(base,type=t,default_reaction_emoji=None))
for obj in good:
    expected=project(obj)
    result=decode(obj)
    assert result==expected,("decode",obj)
    assert all("moderated" not in tag for tag in result["available_tags"] or [])
    assert run(a.binary,"guild-channel-core-response",wire=wire(obj))==core(obj)
    if obj["id"]=="43":assert facade(obj)==dict(common,response=expected),("facade",obj)
assert decode(dict(base,available_tags=[tag]))==decode(dict(base,available_tags=[dict(tag,moderated=False)]))
negative=[{},[],None,True]
for k in ("id","guild_id","name","type","position"):
    bad=dict(base);del bad[k];negative.append(bad)
for k,vs in {"id":[None,43,"01","18446744073709551616"],
             "guild_id":[None,42,"01","18446744073709551616"],
             "type":[None,True,0.0,1,3,10,11,12,17,-1],"name":[None,False,"","x"*101],
             "flags":[None,True,-1,131072,131073],
             "recipients":[[]],"thread_metadata":[{}],"member":[{}]}.items():
    negative.extend(dict(base,**{k:v}) for v in vs)
nested_invalid=[dict(base,available_tags=x) for x in (None,False,{},42)]
nested_invalid.extend(dict(base,available_tags=[x]) for x in (None,{},True,42))
nested_invalid.extend([dict(base,available_tags=[tag,tag]),dict(base,available_tags=[dict(tag,id=str(i+100)) for i in range(21)])])
for k in tag:
    bad=dict(tag);del bad[k];nested_invalid.append(dict(base,available_tags=[bad]))
for k,vs in {"id":[None,45,"01","18446744073709551616"],
             "name":[None,True,"x"*21,"😀"*21],
             "moderated":[None,0,"true"],
             "emoji_id":[42,"01","18446744073709551616","46"],
             "emoji_name":[True,42,"","😀"*65]}.items():
    nested_invalid.extend(dict(base,available_tags=[dict(tag,**{k:v})]) for v in vs)
nested_invalid.extend(dict(base,default_reaction_emoji=v) for v in (False,{},42,[],{"emoji_id":None},{"emoji_name":None},
    {"emoji_id":None,"emoji_name":None},{"emoji_id":"46","emoji_name":"😀"},
    {"emoji_id":46,"emoji_name":None},{"emoji_id":"01","emoji_name":None},
    {"emoji_id":None,"emoji_name":True},{"emoji_id":None,"emoji_name":""},{"emoji_id":None,"emoji_name":"😀"*65}))
for t in (0,2,4,5,13,14):
    nested_invalid.append(dict(base,type=t,available_tags=[]))
    nested_invalid.append(dict(base,type=t,default_reaction_emoji=custom))
# Old core intentionally ignores these unprojected nested fields.
for obj in nested_invalid:
    assert run(a.binary,"guild-channel-core-response",wire=wire(obj))==core(obj),("legacy",obj)
for obj in negative+nested_invalid:
    assert decode(obj) is None,("bad decode",str(obj)[:1000])
    assert facade(obj)==malformed,("bad facade",str(obj)[:1000])
assert facade(dict(base,id="44"))==malformed
other=dict(base,id="44",type=0,name="other",position=1)
lists=[None,[],[base],[dict(base,available_tags=[tag],default_reaction_emoji=custom),other],
       [dict(base,type=0,id=str(i+100)) for i in range(128)]]
for obj in lists:
    assert listing(obj)==project_list(obj)
    assert facade(obj,"list")==dict(common,response=project_list(obj))
bad_lists=[{},True,1,"[]",[None],[{}],[base,base],[dict(base,guild_id="44")],
           [dict(base,type=11)],[dict(base,type=3)],[dict(base,flags=131072)],
           [dict(base,available_tags=[dict(tag,moderated=None)])],
           [dict(base,type=0,id=str(i+100)) for i in range(129)]]
for obj in bad_lists:
    assert listing(obj) is None
    assert facade(obj,"list")==malformed
assert listing([base],"042") is None
assert listing(None,"42/43") is None
for mode in ("single","list"):
    assert facade({"code":50001,"message":"synthetic"},mode,status=403)==dict(common,kind="stop",code=50001,response=None)
    assert facade({"retry_after":1,"global":False,"message":"synthetic"},mode,status=429,retry_ms=2000)==dict(common,kind="defer",code=429,retry_after_ms=2000,response=None)
    assert facade(base,mode,extra=("unsupported",))==dict(common,kind="unsupported_version",code=9,response=None)
    assert facade(base,mode,extra=("invalid",))==dict(common,kind="invalid_id",response=None)
for mode,path in (("single-request","/api/v10/channels/43"),("list-request","/api/v10/guilds/42/channels")):
    assert run(a.consumer,mode)==dict(method="GET",path=path)
raw=json.dumps(dict(base,available_tags=[tag]),separators=(',',':'),ensure_ascii=False)
bodies=[raw.replace('"id":"45"','"id":"45","id":"46"'),
        raw.replace('"moderated":true','"moderated":true,"moderated":false'),
        raw.replace('"name":"label"','"name":"label","extra":{"x":1,"x":2}'),
        raw[:-1],raw.replace('"label"','"\\ud800"'),raw.replace('"label"','"'+"x"*65536+'"'),
        raw.replace('"name":"label"','"name":"label","extra":'+'['*17+'0'+']'*17),
        raw.replace('"name":"label"','"name":"label","extra":'+json.dumps(list(range(129))))]
for b in bodies:assert run(a.binary,"guild-channel-details-response",wire=b,allow_error=True) is None
fixture=dict(base,available_tags=[tag],default_reaction_emoji=custom)
assert run(a.binary,"guild-channel-details-demo","43")==dict(common,response=project(fixture))
assert run(a.binary,"guild-channel-details-list-demo","42")==dict(common,response=project_list([fixture,other]))
assert run(a.binary,"guild-channel-details-demo","44")==malformed
assert run(a.binary,"guild-channel-details-list-demo","44")==malformed
print(f"Forum/media channel display decoder {len(good)}/{len(good)} exact, {len(negative)+len(nested_invalid)}/{len(negative)+len(nested_invalid)} invalid; independent single {len(good)-1}/{len(good)-1} exact, {len(negative)+len(nested_invalid)+1}/{len(negative)+len(nested_invalid)+1} malformed; legacy core {len(good)}/{len(good)} exact positive and {len(nested_invalid)}/{len(nested_invalid)} unchanged omitted-detail cases; moderated true/false 1/1 identical display; nullable list {len(lists)}/{len(lists)} exact, {len(bad_lists)+2}/{len(bad_lists)+2} decoder invalid, {len(bad_lists)}/{len(bad_lists)} facade malformed; 8/8 error/version/id outcomes, 2/2 unchanged routes, raw {len(bodies)}/{len(bodies)}, 4/4 demos")
