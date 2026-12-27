#!/usr/bin/env python3
"""Offline verification of docs-derived protocol inventories. No network or credentials."""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PIN = "391bea74b9b5850901ccc1c61443f7adf31ce5d1"
COUNTS = {
    "gateway_opcodes":13, "gateway_close_codes":14,
    "gateway_send_events":8, "gateway_receive_events":82, "gateway_intents":21,
    "voice_opcodes":24, "voice_close_codes":16, "voice_gateway_versions":8,
    "voice_encryption_modes":7, "voice_protocol_stages":10,
    "interaction_types":5, "interaction_contexts":3, "interaction_callbacks":9,
    "component_types":24, "application_command_types":4,
    "application_command_option_types":11, "entry_point_handler_types":2,
    "application_command_permission_types":3, "application_installation_types":2,
    "application_event_webhook_status":3, "oauth_scopes":29, "oauth_flows":6,
    "oauth_lifecycle":5, "webhook_types":2, "webhook_event_types":12,
}

def require(condition, label):
    if not condition:
        raise ValueError(label)

def read_catalog(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def validate(catalog):
    require(catalog["schema_version"] == 1, "schema version")
    require(catalog["source_commit"] == PIN, "source pin")
    categories = catalog["categories"]
    require(set(categories) == set(COUNTS), "category keys")
    for name, count in COUNTS.items():
        group = categories[name]
        rows = group["records"]
        require(group["denominator"] == len(rows) == count, name+" denominator")
        require(group["counts"] == {"cataloged":count,"implemented":0,"mock_verified":0,"live_verified":0}, name+" counts")
        require(re.fullmatch(r"[a-f0-9]{40}", group["source"]["blob_sha"]) is not None, name+" source hash")
        require(all(row["implementation"] == "not_implemented" for row in rows), name+" status")
        keys = [row.get("value",row.get("name")) for row in rows]
        require(len(set(keys)) == count, name+" unique keys")
        require(None not in keys, name+" missing key")
    # Explicit checks protect sparse opcode and component IDs and gated metadata.
    expected = {
      "gateway_opcodes":[0,1,2,3,4,6,7,8,9,10,11,31,43],
      "gateway_close_codes":[4000,4001,4002,4003,4004,4005,4007,4008,4009,4010,4011,4012,4013,4014],
      "voice_opcodes":[0,1,2,3,4,5,6,7,8,9,11,13,15,21,22,23,24,25,26,27,28,29,30,31],
      "voice_close_codes":[4001,4002,4003,4004,4005,4006,4009,4011,4012,4014,4015,4016,4017,4020,4021,4022],
      "interaction_types":[1,2,3,4,5],
      "interaction_contexts":[0,1,2],
      "interaction_callbacks":[1,4,5,6,7,8,9,10,12],
      "component_types":[1,2,3,4,5,6,7,8,9,10,11,12,13,14,17,18,19,21,22,23,24,25,26,28],
      "application_command_types":[1,2,3,4],
      "application_command_option_types":list(range(1,12)),
      "entry_point_handler_types":[1,2],
      "application_command_permission_types":[1,2,3],
      "application_installation_types":[0,1],
      "application_event_webhook_status":[1,2,3],
      "voice_gateway_versions":list(range(1,9)),
      "webhook_types":[0,1],
    }
    for name, values in expected.items():
        require(sorted(r["value"] for r in categories[name]["records"]) == values, name+" values")
    def index(category):
        return {r.get("name",str(r.get("value"))):r for r in categories[category]["records"]}
    require({r["name"] for r in categories["gateway_intents"]["records"] if r["availability"]=="privileged"} == {"GUILD_MEMBERS","GUILD_PRESENCES","MESSAGE_CONTENT"},"privileged intents")
    require(all(r["value"]==1<<r["bit"] for r in categories["gateway_intents"]["records"]),"intent bitmask")
    require({r["value"] for r in categories["voice_opcodes"]["records"] if r["binary"]} == {25,26,27,28,29,30},"binary voice frames")
    require(index("oauth_scopes")["activities.read"]["availability"]=="unavailable","unavailable scope")
    require(index("oauth_scopes")["relationships.read"]["availability"]=="social_sdk_approval","Social SDK scope")
    require(index("oauth_scopes")["rpc"]["availability"]=="approved_partner","partner scope")
    require(index("interaction_callbacks")["PREMIUM_REQUIRED"]["availability"]=="deprecated_monetization","deprecated callback")
    require(index("interaction_callbacks")["LAUNCH_ACTIVITY"]["availability"]=="activity_enabled","activity gate")
    require(index("webhook_event_types")["QUEST_USER_ENROLLMENT"]["availability"]=="unavailable","quest gate")
    require(len([r for r in categories["gateway_receive_events"]["records"] if r["wire_kind"]=="control"])==3,"control separation")
    require(len([r for r in categories["gateway_receive_events"]["records"] if r["wire_kind"]=="dispatch_candidate"])==79,"dispatch candidates")
    return len(categories)

def plain(text):
    text=re.sub(r"^\[([^\]]+)\]\([^)]+\)$",r"\1",text)
    return text.replace(chr(96),"").replace("\\*","")
def symbol(text): return plain(text).upper().replace(" ","_")
def number(text): return int(plain(text))
def anchor(text):
    m=re.search(r"\]\([^#]+#([^)]*)\)",text)
    require(m is not None,"missing row anchor")
    return m.group(1)
def rows_from(doc, heading):
    lines=doc.splitlines()
    require(lines.count(heading)==1,"missing/duplicate heading: "+heading)
    lines=lines[lines.index(heading)+1:]
    start=next(i for i,s in enumerate(lines) if s.startswith("|"))
    data=[]
    for line in lines[start+2:]:
        if not line.startswith("|"): break
        data.append([x.strip() for x in line[1:-1].split("|")])
    return data

def verify_docs(catalog, docs_root, *, allow_missing=False):
    """Check exact Git blob hashes and catalog rows against a local pinned checkout."""
    cache={}
    checked=[]
    for name, group in catalog["categories"].items():
        source=group["source"]
        path=source["path"]
        if path not in cache:
            f=Path(docs_root)/path
            if not f.exists() and allow_missing:
                cache[path]=None
            else:
                data=f.read_bytes()
                blob=hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
                require(blob==source["blob_sha"],"blob differs: "+path)
                cache[path]=data.decode("utf-8")
        doc=cache[path]
        if doc is None: continue
        records=group["records"]
        if name=="gateway_intents":
            section=doc.split("### List of Intents",1)[1].split(chr(96)*3)[1]
            pairs=[(m[0],int(m[1])) for m in re.findall(r"^(\w+) \(1 << (\d+)\).*$",section,re.M)]
            require([(r["name"],r["bit"]) for r in records]==pairs,name+" source rows")
        elif name=="voice_protocol_stages":
            for row in records:
                require(row["heading"] in doc.splitlines(),name+" heading")
        elif name in {"oauth_flows","oauth_lifecycle"}:
            for row in records:
                require(row["anchor"] in doc,name+" anchor")
        else:
            table=rows_from(doc,source["heading"])
            require(len(table)==len(records),name+" source count")
            for row, cols in zip(records,table):
                if name in {"gateway_opcodes","gateway_close_codes","voice_opcodes","voice_close_codes","component_types"}:
                    require(row["value"]==number(cols[0]),name+" ID")
                    label=plain(cols[1]) if name=="voice_close_codes" else symbol(cols[1])
                    require(row["name"]==label,name+" label")
                elif name in {"gateway_send_events","gateway_receive_events"}:
                    require((row["name"],row["anchor"])==(symbol(cols[0]),anchor(cols[0])),name+" event")
                elif name=="voice_gateway_versions":
                    require((row["value"],row["availability"])==(number(cols[0]),cols[1]),name+" version")
                elif name=="voice_encryption_modes":
                    require(row["name"]==cols[1],name+" mode")
                    require(row["availability"]==cols[3].lower().replace(" ","_").replace("(","").replace(")",""),name+" availability")
                elif name=="oauth_scopes":
                    require(row["name"]==cols[0],name+" scope")
                elif name=="webhook_event_types":
                    require((row["name"],row["anchor"])==(plain(cols[1]),anchor(cols[0])),name+" event")
                else:
                    label=symbol(cols[0]) if name=="webhook_types" else plain(cols[0])
                    require((row["name"],row["value"])==(label,number(cols[1])),name+" enum")
                if name=="gateway_opcodes":
                    require(row["direction"]=={"Send":"send","Receive":"receive","Send/Receive":"both"}[cols[2]],name+" direction")
                if name=="gateway_close_codes":
                    require(row["reconnect"]==(cols[3]=="true"),name+" reconnect")
                if name=="voice_opcodes":
                    require(row["direction"]=={"client":"send","server":"receive","client and server":"both"}[cols[2]],name+" direction")
                    require(row["binary"]==(cols[4]=="X"),name+" binary")
                if name=="component_types":
                    require(row["anchor"]==anchor(cols[1]),name+" anchor")
                    require(row["contexts"]==[x.strip().lower() for x in cols[4].split(",")],name+" contexts")
                    require(row["style"]==cols[3].lower(),name+" style")
        checked.append(name)
    return checked

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog",default=ROOT/"coverage"/"protocol-v10.json",type=Path)
    parser.add_argument("--docs",type=Path,help="local checkout of the exact official docs commit")
    args=parser.parse_args()
    catalog=read_catalog(args.catalog)
    n=validate(catalog)
    print(f"Offline protocol catalog validation: {n}/{n} categories; all implemented/mock/live counts zero")
    if args.docs:
        checked=verify_docs(catalog,args.docs)
        print(f"Pinned official source match: {len(checked)}/{n} categories")
    else:
        print("Official source comparison not requested; pass --docs to qualify source data.")
if __name__=="__main__":
    main()
