"""Independent native consumer oracle; synthetic fixtures, no network."""
from decimal import Decimal, ROUND_CEILING
from pathlib import Path
import json
import random
import subprocess
import sys

binary = str(Path(sys.argv[1]).resolve())
base = dict(limit=None, remaining=None, reset_epoch_ms=None, reset_after_ms=None,
            bucket=None, global_=None, scope=None, retry_after_ms=None)
base["global"] = base.pop("global_")

def packet(status, headers, body):
    return json.dumps(dict(status=status, headers=[dict(name=k,value=v) for k,v in headers],
                           body=body if isinstance(body, str) else json.dumps(body))).encode()

def call(status, headers, body=None, raw=None):
    data = raw if raw is not None else packet(status, headers, {} if body is None else body)
    p = subprocess.run([binary], input=data, capture_output=True, timeout=5)
    if p.returncode:
        assert not p.stdout.strip(), p.stdout
        return None
    return json.loads(p.stdout)

def expect(status, headers, body, *, hdr=None, err=None, rate=None):
    expected = dict(headers={**base, **(hdr or {})},error=err,rate_limit=rate)
    out = call(status,headers,body)
    if out and out["error"] and out["error"]["details_json"] is not None:
        out["error"]["details_json"] = json.loads(out["error"]["details_json"])
    assert out == expected, (status,headers,body,out,expected)

positive=0
expect(200,[],{});positive+=1
expect(200,[("X-RateLimit-Limit","10"),("x-ratelimit-remaining","9"),
            ("x-RaTeLiMiT-ReSeT","1470173023.1234"),("X-RateLimit-Reset-After","1.00001"),
            ("X-RateLimit-Bucket","fixture_a-1"),("Unrelated","ignored")],{},
       hdr=dict(limit=10,remaining=9,reset_epoch_ms=1470173023124,reset_after_ms=1001,bucket="fixture_a-1"));positive+=1
for wait,header,glob,scope in [("0.000001",None,False,None),("1.25","1.249",False,"user"),
                              ("1.25","1.2501",True,"global"),("86400","86400",False,"shared")]:
    body = '{"retry_after":'+wait+',"global":'+json.dumps(glob)+'}'
    hdr={};headers=[]
    if header is not None:
        headers.append(("Retry-After",header));hdr["retry_after_ms"]=int((Decimal(header)*1000).to_integral_value(rounding=ROUND_CEILING))
    if scope:
        headers.append(("X-RateLimit-Scope",scope));hdr["scope"]=scope
    if glob:
        headers.append(("X-RateLimit-Global","true"));hdr["global"]=True
    ms=int((Decimal(wait)*1000).to_integral_value(rounding=ROUND_CEILING))
    expect(429,headers,body,hdr=hdr,rate=dict(code=None,message=None,body_wait_ms=ms,**{"global":glob},conservative_wait_ms=max(ms,hdr.get("retry_after_ms",0))))
    positive+=1
error=dict(code=50035,message="synthetic form error",errors={"field":{"0":{"_errors":[{"code":"FIXTURE_REQUIRED","message":"synthetic"},{"code":7,"message":"synthetic 2"}]}}})
expect(400,[],error,err=dict(code=error["code"],message=error["message"],details_json=error["errors"]));positive+=1
expect(403,[],dict(code=50001,message="fixture"),err=dict(code=50001,message="fixture",details_json=None));positive+=1
expect(503,[],{"message":"fixture no JSON contract"});positive+=1
expect(429,[],dict(code=0,message="fixture",retry_after=1.5,**{"global":False}),
       rate=dict(code=0,message="fixture",body_wait_ms=1500,**{"global":False},conservative_wait_ms=1500));positive+=1

# Deterministic Decimal oracle across sub-ms, whole-second and maximum bounds.
rng=random.Random(20261227)
decimal_cases=0
for text in ["0","0.0","0.000000001","1.0000","1.001","1.00101","86399.999999","86400"] + [f"{rng.randrange(86400)}.{rng.randrange(10000000):07d}" for _ in range(120)]:
    ms=int((Decimal(text)*1000).to_integral_value(rounding=ROUND_CEILING))
    expect(200,[("X-RateLimit-Reset-After",text)],{},hdr=dict(reset_after_ms=ms))
    decimal_cases+=1

negative=[]
def reject(status, headers, body=None):
    assert call(status,headers,body) is None,(status,headers,body)
    negative.append(1)
for name in ["X-RateLimit-Limit","X-RateLimit-Remaining","X-RateLimit-Reset","X-RateLimit-Reset-After","X-RateLimit-Bucket","Retry-After"]:
    reject(200,[(name,"1"),(name.lower(),"1")])
for s in ["","-1","+1","1e1"," 1","1 ","1.","1.0.0",".1","NaN","86400.000001","999999999999999999999999","1,2","1\r\n"]:
    reject(200,[("X-RateLimit-Reset-After",s)])
for s in ["1.0","-1","9007199254740992","true","1_000"]:
    reject(200,[("X-RateLimit-Limit",s)])
reject(200,[("X-RateLimit-Limit","3"),("X-RateLimit-Remaining","4")])
reject(200,[("X-RateLimit-Scope","user")])
reject(200,[("X-RateLimit-Global","true")])
reject(429,[("X-RateLimit-Global","false")],dict(retry_after=1,**{"global":False}))
reject(429,[("X-RateLimit-Global","true"),("X-RateLimit-Scope","user")],dict(retry_after=1,**{"global":True}))
reject(429,[("X-RateLimit-Scope","global")],dict(retry_after=1,**{"global":False}))
reject(429,[("X-RateLimit-Scope","unknown")],dict(retry_after=1,**{"global":False}))
reject(429,[("X-RateLimit-Global","true"),("x-ratelimit-global","true")],dict(retry_after=1,**{"global":True}))
for s in ["https://fixture","a,b","a b","a/b","a\n","x"*129]:
    reject(200,[("X-RateLimit-Bucket",s)])
reject(200,[("bad name","value")])
reject(200,[("x","v")]*65)
reject(600,[])
for b in [{"global":False},{"retry_after":1},{"retry_after":True,"global":False},{"retry_after":"1","global":False},{"retry_after":0,"global":False},{"retry_after":1,"global":"false"},{"retry_after":1,"global":False,"code":True},{"retry_after":1,"global":False,"message":None}]:
    reject(429,[],b)
for b in [{},{"code":1},{"code":"1","message":"fixture"},{"code":1,"message":False},{"code":-1,"message":"fixture"}, {"code":1,"message":"fixture","errors":None},{"code":1,"message":"fixture","errors":{"_errors":[{"code":True,"message":"fixture"}]}},{"code":1,"message":"fixture","errors":{"_errors":[{"code":"FIXTURE"}]}},{"code":1,"message":"fixture","errors":{"_errors":[],"field":{}}},{"code":1,"message":"fixture","errors":{"field":"not_object"}}]:
    reject(400,[],b)
reject(400,[],'{"code":1,"code":2,"message":"fixture"}')
reject(400,[],'{"code":1,"message":"fixture","errors":{"field":{"_errors":[{"code":"A","message":"fixture","message":"dupe"}]}}}')
reject(429,[],'{"retry_after":0.001,"retry_after":999,"global":false}')
reject(400,[],'{"code":1,"message":"\\ud800"}')
reject(400,[],'{"code":1,"message":"'+("x"*65536)+'"}')
print(f"REST contract native consumer: {positive}/{positive} exact structured responses; {decimal_cases}/{decimal_cases} integer millisecond oracle; {len(negative)}/{len(negative)} malformed inputs refused")
