"""Independent offline rich-embed text display projection fixtures.

This oracle uses only authored synthetic objects; it does not open a
connection, inspect message envelopes or create a request/payload.
"""
import argparse
import datetime
import json
import re
import subprocess

ARGUMENTS=argparse.ArgumentParser()
ARGUMENTS.add_argument("--binary",required=True)
ARGUMENTS.add_argument("--consumer",required=True)

def wire(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(",",":"))

def instant(raw):
    # Independent calendar calculation; preserve up to nine fractional digits.
    m=re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:\.(\d{1,9}))?(Z|[+-]\d{2}:\d{2})",raw)
    assert m,raw
    year,month,day,hour,minute,second=map(int,m.groups()[:6])
    ordinal=datetime.date(year,month,day).toordinal()
    zone=m[8]
    offset=0
    if zone!="Z":
        offset=(int(zone[1:3])*3600+int(zone[4:6])*60)*(1 if zone[0]=="+" else -1)
    return dict(utc_seconds=(ordinal-datetime.date(1970,1,1).toordinal())*86400+
                hour*3600+minute*60+second-offset,nanoseconds=int((m[7] or "").ljust(9,"0")))

def expected(obj):
    fields=obj.get("fields")
    footer=obj.get("footer")
    timestamp=obj.get("timestamp")
    return dict(display=dict(type=obj.get("type"),title=obj.get("title"),
                             description=obj.get("description"),color=obj.get("color"),
                             timestamp=timestamp,
                             fields=None if fields is None else [
                                 dict(name=f["name"],value=f["value"],inline=f.get("inline")) for f in fields
                             ],
                             footer=footer),
                timestamp_instant=None if timestamp is None else instant(timestamp),
                text_scalar_count=len(obj.get("title",""))+len(obj.get("description",""))+
                     sum(len(f["name"])+len(f["value"]) for f in fields or [])+
                     len((footer or {}).get("text","")))

def execute(binary,mode,body,allow_error=False):
    r=subprocess.run([binary,mode],input=body,text=True,capture_output=True,timeout=4)
    if r.returncode:
        assert allow_error and not r.stdout.strip(),(r.returncode,r.stdout[:160],r.stderr[:160])
        return None
    return json.loads(r.stdout)

def field(name,value,inline=None):
    f=dict(name=name,value=value)
    if inline is not None:
        f["inline"]=inline
    return f

# Explicit independently authored positive cases and boundaries. Text is
# deliberately untrimmed; scalar lengths differ from UTF-8 byte lengths.
positive=[
    {},{"type":"rich"},{"title":""},{"description":""},{"fields":[]},{"footer":{"text":""}},
    {"title":"  label  ","description":"😀","footer":{"text":"e\u0301"}},
    {"type":"rich","fields":[field("n","v"),field("n","v",False),field("n","v",True),
                            field("a","z"),field("n","v")]},
    {"fields":[field("","",True),field("","",False),field("","")]},
    {"title":"A","description":"B","footer":{"text":"C"},"fields":[field("D","E")]},
]
for key,cap in (("title",256),("description",4096)):
    for count in (1,cap-1,cap):
        positive.append({key:"x"*count})
        positive.append({key:"😀"*count})
    positive.append({key:" "+("x"*(cap-2))+" "})
for key,cap in (("name",256),("value",1024)):
    for count in (1,cap-1,cap):
        for ch in ("x","😀"):
            f=field("n","v")
            f[key]=ch*count
            positive.append({"fields":[f]})
    f=field("n","v")
    f[key]="e\u0301"*(cap//2)
    positive.append({"fields":[f]})
for count in (1,2047,2048):
    for ch in ("x","😀"):
        positive.append({"footer":{"text":ch*count}})
positive.extend([
    {"footer":{"text":" "+("x"*2046)+" "}},
    {"fields":[field(str(i%3),"v",bool(i%2)) for i in range(24)]},
    {"fields":[field("same","value") for _ in range(25)]},
    {"description":"x"*4096,"footer":{"text":"😀"*1903}},
    {"description":"😀"*4096,"footer":{"text":"x"*1904}},
    {"title":"x"*256,"description":"x"*4096,"fields":[field("x"*256,"x"*1024)],
     "footer":{"text":"x"*368}},
])
for color in (0,1,0x123456,0xFFFFFF):
    positive.append({"color":color})
for ts in (
    "1970-01-01T00:00:00Z","1970-01-01T01:00:00.123456789+01:00",
    "1969-12-31T23:59:59.1Z","2000-02-29T12:34:56.001234-05:30",
    "0001-01-01T00:00:00+00:00","9999-12-31T23:59:59.999999999Z",
    "2024-12-31T23:30:00+01:00","2024-01-01T00:00:00-03:30",
    "2024-01-01T00:00:00.000000001Z",
):
    positive.append({"timestamp":ts})
positive.append(dict(type="rich",title="demo",description="details",color=0xABCDEF,
                     timestamp="2000-02-29T12:34:56.123456Z",fields=[field("k","v",False)],
                     footer={"text":"footer"}))

negative=[None,[],True,False,1,"text",[{}]]
for key in ("type","title","description","color","timestamp","fields","footer"):
    negative.append({key:None})
for key in ("type","title","description","timestamp"):
    for bad in (False,0,1.0,[],{}):
        negative.append({key:bad})
for kind in ("Rich","", "image","video","audio","gifv","article","link","poll_result","components","unknown"):
    negative.append({"type":kind})
for key in ("url","image","thumbnail","video","audio","provider","author","flags","components",
            "content","channel_id","embeds","user","id","type_hint","extra"):
    negative.append({key:"inert rejected field"})
for key,cap in (("title",256),("description",4096)):
    negative.extend(({key:"x"*(cap+1)},{key:"😀"*(cap+1)},{key:" "+("x"*cap)}))
for bad in (False,0,"array",{}):
    negative.append({"fields":bad})
for item in (None,False,0,"field",[],{},{"name":"n"},{"value":"v"},
             {"name":"n","value":"v","extra":False},{"name":"n","value":"v","inline":False,"extra":False}):
    negative.append({"fields":[item]})
for key in ("name","value"):
    for bad in (None,False,0,1.0,[],{}):
        f=field("n","v"); f[key]=bad
        negative.append({"fields":[f]})
for bad in (None,0,1,"false",[],{}):
    f=field("n","v"); f["inline"]=bad
    negative.append({"fields":[f]})
for key,cap in (("name",256),("value",1024)):
    for bad in ("x"*(cap+1),"😀"*(cap+1)," "+("x"*cap)):
        f=field("n","v"); f[key]=bad
        negative.append({"fields":[f]})
negative.append({"fields":[field("n","v") for _ in range(26)]})
for bad in (False,0,"footer",[],{},{"icon_url":"inert"},{"text":None},{"text":False},
            {"text":"f","icon_url":"inert"},{"text":"f","proxy_icon_url":"inert"},{"text":"f","extra":0}):
    negative.append({"footer":bad})
negative.extend([
    {"footer":{"text":"x"*2049}},{"footer":{"text":"😀"*2049}},{"footer":{"text":" "+"x"*2048}},
    {"description":"x"*4096,"footer":{"text":"😀"*1905}},
    {"title":"x"*256,"description":"x"*4096,"fields":[field("x"*256,"x"*1024)],
     "footer":{"text":"x"*369}},
])
for color in (-1,0x1000000,2147483647,18446744073709551615,1.0,1.5,False,"1",[],{}):
    negative.append({"color":color})
for timestamp in (
    "", "1970-01-01", "1970-01-01T00:00:00", "1970-01-01t00:00:00z",
    "1970-01-01T00:00:00-00:00", "1970-01-01T24:00:00Z", "1970-01-01T00:60:00Z",
    "1970-01-01T00:00:60Z", "1900-02-29T00:00:00Z", "2024-02-30T00:00:00Z",
    "0000-01-01T00:00:00Z", "2024-01-01T00:00:00.1234567890Z",
    "2024-01-01T00:00:00+24:00","2024-01-01T00:00:00+01:60",
    "2024-01-01T00:00:00.Z","2024-01-01T00:00:00Ztail",
):
    negative.append({"timestamp":timestamp})
# Raw duplicate/escaped duplicate, malformed Unicode, depth/body/container
# and ambiguous numeric/JSON controls. Each must reject without stdout data.
raw=[
    '{"title":"a","title":"b"}',
    '{"title":"a","\\u0074itle":"b"}',
    '{"fields":[{"name":"n","value":"v","name":"x"}]}',
    '{"fields":[{"name":"n","value":"v","inline":false,"\\u0069nline":true}]}',
    '{"footer":{"text":"a","text":"b"}}',
    '{"footer":{"text":"a","\\u0074ext":"b"}}',
    '{"title":"\\ud800"}','{"description":"\\udfff"}',
    '{"fields":[{"name":"\\ud800","value":"v"}]}',
    '{"title":"unterminated','{"title":"t"} trailing','{"color":01}',
    '{"color":1.0}','{"color":1e0}','{"color":-0}',
    '{"color":1e999}','{"title":"'+("x"*65536)+'"}',
    '{"fields":'+("["*17)+'0'+("]"*17)+'}',
    '{"fields":'+wire([field("n","v") for _ in range(129)])+'}',
]
# Exact positive/negative fixtures compare parsed JSON rather than incidental
# serialization order. All values and expected calculations are independent
# of the Blood implementation and do not contact any API.
def main():
    a=ARGUMENTS.parse_args()
    lanes=((a.binary,"rich-embed-text-display"),(a.consumer,"display"))
    for binary,mode in lanes:
        for i,obj in enumerate(positive):
            assert execute(binary,mode,wire(obj))==expected(obj),(mode,"positive",i)
        for i,obj in enumerate(negative):
            assert execute(binary,mode,wire(obj)) is None,(mode,"negative",i)
        for i,body in enumerate(raw):
            assert execute(binary,mode,body,allow_error=True) is None,(mode,"raw",i)
    print(f"Rich embed text display native/external {len(positive)}/{len(positive)} exact each, "
          f"{len(negative)}/{len(negative)} invalid each, {len(raw)}/{len(raw)} raw controls each; "
          "local untrimmed scalar limits and per-object 6000 budget, absent/present, ordered repeated fields, "
          "strict text-only allowlist, inert color and timestamp; no transport or message access")

if __name__=="__main__":
    main()
