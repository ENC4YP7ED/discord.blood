"""Independent offline exact-locale dictionary and passive label selection oracle."""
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
def wire(obj):return json.dumps(obj,ensure_ascii=False)
# Independently enumerated from pinned official table and standard enum.
doc_codes="id da de en-GB en-US es-ES es-419 fr hr it lt hu nl no pl pt-BR ro fi sv-SE vi tr cs el bg ru uk hi th zh-CN ja zh-TW ko".split()
pin_only=["ar","he"]
codes=doc_codes+pin_only
assert len(set(doc_codes))==32 and len(set(codes))==34
def loc(code):return dict(code=code,provenance="pinned_only" if code in pin_only else "docs_and_pin")
def project(obj):
    return dict(entries=None if obj is None else [dict(locale=loc(k),text=v) for k,v in obj.items()])
def selection(obj,code,default):
    value=None if obj is None else obj.get(code)
    used=value is not None and value!=default
    return dict(locale=loc(code),text=value if used else default,used_localization=used)
def nmap(obj,kind):return run(a.binary,"display-localization-map",kind,wire=wire(obj))
def emap(obj,kind):return run(a.consumer,"map",kind,wire=wire(obj))
def nselect(obj,kind,code,default):return run(a.binary,"display-localization-select",kind,code,default,wire=wire(obj))
def eselect(obj,kind,code,default):return run(a.consumer,"select",kind,code,default,wire=wire(obj))
kinds=("name","description","choice_label")
valid=[]
for k in kinds:
    valid += [(k,None),(k,{})]
    valid += [(k,{code:"label"}) for code in codes]
    valid += [(k,{code:"L"+str(i) for i,code in enumerate(codes)}),
              (k,{code:"L"+str(i) for i,code in enumerate(reversed(codes))}),
              (k,{"de":"é","ja":"日本語","ar":"العربية"}),
              (k,{"en-US":"e\u0301","zh-CN":"😀"})]
valid += [("name",{"de":"😀"*32}),("name",{"de":"x"}),
          ("description",{"de":""}),("description",{"fr":"😀"*100}),
          ("choice_label",{"de":"x"}),("choice_label",{"fr":"😀"*100}),
          ("name",{"de":"  unnormalized  "}),("description",{"de":"line\nfeed"})]
for kind,obj in valid:
    assert nmap(obj,kind)==project(obj),("native map",kind,obj)
    assert emap(obj,kind)==project(obj),("external map",kind,obj)
invalid=[]
for k in kinds:
    invalid += [(k,x) for x in ([],True,42,"map",[{}])]
    invalid += [(k,{code:"label"}) for code in ("xx","en","en-us","EN-US","pt-PT","zh-HK","es-419 ","ar-SA","HE","de_DE","")]
    invalid += [(k,{"de":x}) for x in (None,False,42,1.0,[],{})]
    invalid += [(k,{**{code:"x" for code in codes},"xx":"x"})]
invalid += [("name",{"de":""}),("name",{"de":"x"*33}),("name",{"de":"😀"*33}),
            ("description",{"de":"x"*101}),("description",{"de":"😀"*101}),
            ("choice_label",{"de":""}),("choice_label",{"de":"x"*101}),("choice_label",{"de":"😀"*101}),
            ("invalid",{"de":"label"}),("NAME",{"de":"label"})]
for kind,obj in invalid:
    assert nmap(obj,kind) is None,("bad native map",kind,obj)
    assert emap(obj,kind) is None,("bad external map",kind,obj)
# Exact locale only. No fallback to a related language, account or device.
selections=[]
for kind in kinds:
    selections += [(kind,{"de":"Anzeige"},"de","label"),
                   (kind,{"de":"label"},"de","label"),
                   (kind,{"de":"Anzeige"},"en-US","label"),
                   (kind,{"en-US":"local"},"en-GB","label"),
                   (kind,None,"ar","label"),
                   (kind,{},"he","label")]
    selections += [(kind,{code:"local"},code,"label") for code in codes]
selections += [("description",{"de":""},"de","default"),("description",{"de":""},"de",""),
               ("description",{},"de",""),("name",{"de":"😀"*32},"de","x"*32),
               ("choice_label",{"de":"😀"*100},"de","x"*100)]
for kind,obj,code,default in selections:
    exp=selection(obj,code,default)
    assert nselect(obj,kind,code,default)==exp,("native selection",kind,obj,code)
    assert eselect(obj,kind,code,default)==exp,("external selection",kind,obj,code)
bad_selection=[]
for kind in kinds:
    bad_selection += [(kind,{"de":"label"},code,"label") for code in ("xx","en-us","DE","de ","")]
    bad_selection += [(kind,{"xx":"ignored"},"de","label"),(kind,{"de":None},"de","label")]
bad_selection += [("name",{"de":"local"},"de",""),("name",{"de":"local"},"de","x"*33),
                  ("description",{},"de","x"*101),("choice_label",{},"de",""),
                  ("choice_label",{},"de","😀"*101),("invalid",{},"de","label")]
for kind,obj,code,default in bad_selection:
    assert nselect(obj,kind,code,default) is None,("bad native selection",kind,obj,code)
    assert eselect(obj,kind,code,default) is None,("bad external selection",kind,obj,code)
raw_cases=['{"de":"a","de":"b"}','{"de":"a","\\u0064e":"b"}','{"de":"a"', '{"de":"\\ud800"}',
           '{"de":"'+"x"*65536+'"}','{"de":'+'['*17+'0'+']'*17+'}',
           '{"de":'+json.dumps(list(range(129)))+'}','{"de":"a","xx":"b"}']
for b in raw_cases:
    assert run(a.binary,"display-localization-map","name",wire=b,allow_error=True) is None
    assert run(a.consumer,"map","name",wire=b,allow_error=True) is None
    assert run(a.binary,"display-localization-select","name","de","label",wire=b,allow_error=True) is None
    assert run(a.consumer,"select","name","de","label",wire=b,allow_error=True) is None
print(f"Display localization map native/external {len(valid)}/{len(valid)} exact each, {len(invalid)}/{len(invalid)} invalid each; docs32 + pin-only2 codes checked in all three field classes, null/empty distinction; explicit locale selection {len(selections)}/{len(selections)} exact each, {len(bad_selection)}/{len(bad_selection)} invalid each; raw controls {len(raw_cases)}/{len(raw_cases)} each map/selection and native/external")
