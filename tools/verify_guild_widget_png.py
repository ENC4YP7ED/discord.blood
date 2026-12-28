"""Independent authored binary PNG framing fixture oracle; never fetches an image."""
import argparse,json,struct,subprocess,zlib
p=argparse.ArgumentParser()
p.add_argument('--binary',required=True)
p.add_argument('--consumer',required=True)
a=p.parse_args()
def run(binary,*mode,wire=b"",allow_error=False):
    if isinstance(wire,str):wire=wire.encode()
    r=subprocess.run([binary,*mode],input=wire,capture_output=True,timeout=5)
    if r.returncode:
        assert allow_error and not r.stdout.strip(),(r.returncode,r.stdout,r.stderr)
        return None
    return json.loads(r.stdout)
SIG=b"\x89PNG\r\n\x1a\n"
def chunk(k,d):return struct.pack("!I",len(d))+k+d+struct.pack("!I",zlib.crc32(k+d)&0xffffffff)
def ihdr(w=1,h=1,depth=8,color=2,comp=0,filt=0,inter=0):
    return chunk(b"IHDR",struct.pack("!IIBBBBB",w,h,depth,color,comp,filt,inter))
IEND=chunk(b"IEND",b"")
def pixel_data(depth,color):
    samples={0:1,2:3,3:1,4:2,6:4}[color]
    return zlib.compress(b"\x00"+bytes((depth*samples+7)//8))
def png(hdr,idats,*,pre=(),post=()):
    return SIG+hdr+b"".join(pre)+b"".join(chunk(b"IDAT",d) for d in idats)+b"".join(post)+IEND
def meta(w,h,depth,color,inter,body,*,chunk_count=3,idat_chunks=1,idat_bytes=None,palette_entries=None):
    if idat_bytes is None:idat_bytes=len(pixel_data(depth,color))
    return dict(width=w,height=h,bit_depth=depth,color_type=color,compression_method=0,filter_method=0,interlace_method=inter,byte_length=len(body),chunk_count=chunk_count,idat_chunks=idat_chunks,idat_bytes=idat_bytes,palette_entries=palette_entries)
def decode(body,allow_error=False):
    return run(a.binary,"guild-widget-png-metadata",wire=body,allow_error=allow_error)
def facade(body,mode="none",status=200,ctype="image/png",extra=(),retry_ms=0,allow_error=False):
    return run(a.consumer,mode,*extra,wire=json.dumps(dict(status=status,retry_after_ms=retry_ms,content_type=ctype,body=list(body))),allow_error=allow_error)
common={"kind":"ok","code":0,"retry_after_ms":0,"global":False}
malformed=dict(common,kind="malformed",metadata=None)
valid=[]
# All legal depth/color pairs; synthetic 1x1 PNG scanlines. Interlace1 also
# valid for 1x1 (one Adam7 pass). Python zlib independently creates compressed bytes.
for color,depths in ((0,(1,2,4,8,16)),(2,(8,16)),(3,(1,2,4,8)),(4,(8,16)),(6,(8,16))):
    for depth in depths:
        for inter in (0,1):
            pre=(chunk(b"PLTE",b"\x00\x00\x00"),) if color==3 else ()
            data=pixel_data(depth,color)
            body=png(ihdr(depth=depth,color=color,inter=inter),[data],pre=pre)
            valid.append((body,meta(1,1,depth,color,inter,body,chunk_count=3+len(pre),idat_bytes=len(data),palette_entries=1 if pre else None)))
data=pixel_data(8,2)
body=png(ihdr(),[b"",data[:3],data[3:]],pre=(chunk(b"tEXt",b"Fixture\x00local"),),post=(chunk(b"tEXt",b"Other\x00local"),))
valid.append((body,meta(1,1,8,2,0,body,chunk_count=7,idat_chunks=3,idat_bytes=len(data))))
body=png(ihdr(),[data],pre=(chunk(b"PLTE",b"\x00\x00\x00\xff\xff\xff"),))
valid.append((body,meta(1,1,8,2,0,body,chunk_count=4,palette_entries=2)))
# Structural-only acceptance explicitly DOES NOT establish valid zlib or pixels.
# These fixtures test dimension/length/count bounds and inert ancillary framing.
framing=[]
body=png(ihdr(8192,2048),[b"not-decompressed"])
framing.append((body,meta(8192,2048,8,2,0,body,idat_bytes=16)))
body=png(ihdr(),[b"x"],pre=tuple(chunk(b"tEXt",b"") for _ in range(253)))
framing.append((body,meta(1,1,8,2,0,body,chunk_count=256,idat_bytes=1)))
# Exactly the input-byte cap, not an accepted oversize. Ancillary bytes
# are inert; this is framing-only, not an assertion that the content decodes.
small=png(ihdr(),[b"x"])
filler=262144-len(small)-12
body=png(ihdr(),[b"x"],pre=(chunk(b"tEXt",bytes(filler)),))
assert len(body)==262144
framing.append((body,meta(1,1,8,2,0,body,chunk_count=4,idat_bytes=1)))
for body,expected in valid+framing:
    assert decode(body)==expected,("metadata",expected)
    assert facade(body)==dict(common,metadata=expected),("facade",expected)
base=png(ihdr(),[data])
base_meta=meta(1,1,8,2,0,base)
bad=[b"",b"not png",SIG,base+b"x",SIG+IEND,
     SIG+chunk(b"JHDR",b"\x00"*13)+chunk(b"IDAT",data)+IEND,
     png(chunk(b"IHDR",b"\x00"*12),[data]),
     png(chunk(b"IHDR",b"\x00"*14),[data]),
     png(ihdr(0,1),[data]),png(ihdr(1,0),[data]),png(ihdr(8193,1),[data]),png(ihdr(1,8193),[data]),png(ihdr(8192,2049),[data]),
     png(ihdr(comp=1),[data]),png(ihdr(filt=1),[data]),png(ihdr(inter=2),[data]),
     png(ihdr(),[]),png(ihdr(),[b""]),SIG+ihdr()+chunk(b"IDAT",data),
     SIG+ihdr()+chunk(b"IDAT",data)+chunk(b"IEND",b"x"),
     SIG+ihdr()+IEND+chunk(b"IDAT",data)+IEND,
     png(ihdr(),[data],pre=(ihdr(),)),
     png(ihdr(),[data],pre=(chunk(b"ABCD",b"x"),)),
     png(ihdr(),[data],pre=(chunk(b"tEct",b"x"),)),
     png(ihdr(),[data],pre=(chunk(b"tE1t",b"x"),)),
     png(ihdr(),[data],pre=(chunk(b"acTL",b"x"),)),
     png(ihdr(),[data],pre=(chunk(b"fcTL",b"x"),)),
     png(ihdr(),[data],post=(chunk(b"fdAT",b"x"),)),
     SIG+ihdr()+chunk(b"IDAT",data[:3])+chunk(b"tEXt",b"x")+chunk(b"IDAT",data[3:])+IEND,
     png(ihdr(color=3),[data]),
     png(ihdr(depth=1,color=3),[data],pre=(chunk(b"PLTE",b"\x00"*9),)),
     png(ihdr(),[data],pre=(chunk(b"PLTE",b""),)),
     png(ihdr(),[data],pre=(chunk(b"PLTE",b"x"),)),
     png(ihdr(),[data],pre=(chunk(b"PLTE",b"\x00"*771),)),
     png(ihdr(color=0),[data],pre=(chunk(b"PLTE",b"\x00"*3),)),
     png(ihdr(color=4),[data],pre=(chunk(b"PLTE",b"\x00"*3),)),
     png(ihdr(),[data],pre=(chunk(b"PLTE",b"\x00"*3),chunk(b"PLTE",b"\x00"*3))),
     png(ihdr(),[data],post=(chunk(b"PLTE",b"\x00"*3),)),
     png(ihdr(),[b"x"],pre=tuple(chunk(b"tEXt",b"") for _ in range(254))),
     SIG+ihdr()+struct.pack("!I",0xffffffff)+b"IDAT"+b"\x00"*4+IEND]
for color in range(8):
    for depth in (0,1,2,3,4,8,16,32):
        okay=((color==0 and depth in (1,2,4,8,16)) or (color==3 and depth in (1,2,4,8)) or (color in (2,4,6) and depth in (8,16)))
        if not okay:bad.append(png(ihdr(depth=depth,color=color),[b"x"]))
for body in bad:
    assert decode(body) is None,body[:45]
    assert facade(body)==malformed,body[:45]
# Every truncation and one-bit flip of a complete synthetic PNG is rejected;
# CRC is corruption detection, not authentication.
for i in range(len(base)):
    assert decode(base[:i]) is None,("truncate",i)
    corrupt=bytearray(base);corrupt[i]^=1
    assert decode(corrupt) is None,("flip",i)
assert decode(b"x"*262145,allow_error=True) is None
for ctype in ("application/json","image/jpeg","IMAGE/PNG","image/png; charset=utf-8",""):
    assert facade(base,ctype=ctype)==malformed
for mode in ("none","shield","banner1","banner2","banner3","banner4"):
    suffix="" if mode=="none" else "?style="+mode
    assert run(a.consumer,mode,"request")==dict(method="GET",path="/api/v10/guilds/42/widget.png"+suffix)
    assert facade(base,mode)==dict(common,metadata=base_meta)
    for sid in ("0","42","18446744073709551615"):
        assert run(a.binary,"guild-widget-png-request",sid,mode)==dict(method="GET",path="/api/v10/guilds/"+sid+"/widget.png"+suffix)
    for sid in ("","01","-1","42/3","42?x=2","18446744073709551616"):
        assert run(a.binary,"guild-widget-png-request",sid,mode) is None
for style in ("","SHIELD","banner0","banner5","shield&x=1","shield%20","https://example.invalid"):
    assert run(a.binary,"guild-widget-png-request","42",style) is None
    assert run(a.consumer,style,"request") is None
error=json.dumps({"code":10004,"message":"synthetic"}).encode()
assert facade(error,status=404,ctype="application/json")==dict(common,kind="stop",code=10004,metadata=None)
assert facade(json.dumps({"retry_after":1,"global":False,"message":"synthetic"}).encode(),status=429,ctype="application/json",retry_ms=2000)==dict(common,kind="defer",code=429,retry_after_ms=2000,metadata=None)
assert facade(error,status=404,ctype="image/png")==dict(common,kind="malformed",code=404,metadata=None)
assert facade(base,extra=("unsupported",))==dict(common,kind="unsupported_version",code=9,metadata=None)
assert facade(base,extra=("invalid",))==dict(common,kind="invalid_id",metadata=None)
# Replace a real byte with a type/range abuse that could otherwise coerce
# to the original value. Such an envelope must not expose PNG metadata.
for offset,v in ((0,-119),(0,393),(19,1.0),(19,True),(19,"1"),(17,None)):
    octets=list(base);octets[offset]=v
    badwire=json.dumps(dict(status=200,retry_after_ms=0,content_type="image/png",body=octets))
    assert run(a.consumer,"none",wire=badwire,allow_error=True) in (None,malformed),(offset,v)
fixture_data=zlib.compress(b"\x00\x11\x22\x33");fixture=png(ihdr(),[fixture_data])
fixture_meta=meta(1,1,8,2,0,fixture,idat_bytes=len(fixture_data))
assert run(a.binary,"guild-widget-png-demo","42","none")==dict(common,metadata=fixture_meta)
assert run(a.binary,"guild-widget-png-demo","42","banner4")==dict(common,metadata=fixture_meta)
assert run(a.binary,"guild-widget-png-demo","43","none")==dict(common,kind="stop",code=10004,metadata=None)
print(f"Widget PNG structural metadata {len(valid)}/{len(valid)} valid synthetic images, {len(framing)}/{len(framing)} framing-only bounds; {len(bad)}/{len(bad)} invalid decoder and separate facade; {len(base)}/{len(base)} truncations, {len(base)}/{len(base)} byte mutations, 1/1 cap, 5/5 content-type refusals, 24/24 valid and 50/50 invalid request variants, 6/6 styled facades, 5/5 error/version/ID outcomes, 6/6 malformed octet envelopes, 3/3 demos")
