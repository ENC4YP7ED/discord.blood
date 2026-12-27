"""Independent, synthetic oracle for the public UserResponse decoder."""
import argparse
import json
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument('--binary', required=True)
args = parser.parse_args()
base = dict(id='42', username='fixture', avatar=None, discriminator='0',
            public_flags=0, flags=0, global_name=None, primary_guild=None)
optional = ('bot', 'system', 'banner', 'accent_color', 'avatar_decoration_data', 'collectibles')
presence = optional[2:]
positive = []
negative = []
def fixture(changes):
    return dict(base, **changes)
def expect(doc):
    return {'user': {**{k: None for k in optional}, **doc}, 'present':{k:k in doc for k in presence}}
positive += [base, fixture({k:None for k in presence}), fixture(dict(bot=True,system=False,banner='h',accent_color=0,avatar_decoration_data={'asset':'asset','sku_id':None},collectibles={'nameplate':None})), fixture(dict(primary_guild={'identity_guild_id':None,'identity_enabled':None,'tag':None,'badge':None}))]
for i in [-2147483648,2147483647]:
    positive.append(fixture(dict(public_flags=i,accent_color=i)))
for i in [-9007199254740991,9007199254740991]:
    positive.append(fixture(dict(flags=i)))
for pal in 'crimson berry sky teal forest bubble_gum violet cobalt clover lemon white black'.split():
    positive.append(fixture(dict(collectibles={'nameplate': {'sku_id':'18446744073709551615','asset':'a','label':'l','palette':pal}})))
for k in base:
    x=dict(base); del x[k]; negative.append(x)
for k,vs in {'id':['01','-1','18446744073709551616',42,None], 'username':[None,42,True],
             'public_flags':[-2147483649,2147483648,False,1.25,1.0], 'flags':[-9007199254740992,9007199254740992,True,1.0],
             'bot':[None,1,'true'], 'system':[None,0], 'avatar':[False,7], 'global_name':[[],False], 'banner':[1], 'accent_color':[False,2147483648],
             'primary_guild':[{},[]], 'avatar_decoration_data':[{}, {'asset':'a'},{'asset':'a','sku_id':'01'}],
             'collectibles':[{}, {'nameplate':{}}, {'nameplate':{'sku_id':None,'asset':'a','label':'l','palette':'unknown'}}]}.items():
    negative.extend(fixture({k:v}) for v in vs)
def run(doc):
    result = subprocess.run([args.binary,'public-user-response'], input=json.dumps(doc,separators=(',',':')), text=True,capture_output=True, timeout=3)
    assert result.returncode == 0, (doc,result.stderr)
    return json.loads(result.stdout)
for doc in positive:
    assert run(doc) == expect(doc), doc
for doc in negative:
    assert run(doc) is None, doc
print(f'Public UserResponse fixture outputs {len(positive)}/{len(positive)}; invalid schema rejections {len(negative)}/{len(negative)}')

body = json.dumps(base,separators=(',',':'))
raw_bad = [body.replace('"id":"42"','"id":"42","id":"43"'),
           body.replace('"id":"42"','"id":"42","id":"01"'),
           body.replace('"fixture"','"\\ud800"'), body[:-1],
           body.replace('"fixture"','"'+('x'*65536)+'"')]
for wire in raw_bad:
    result=subprocess.run([args.binary,'public-user-response'],input=wire,text=True,capture_output=True,timeout=3)
    assert (result.returncode != 0 and not result.stdout.strip()) or result.stdout.strip()=='null'
print(f'Raw invalid envelope controls {len(raw_bad)}/{len(raw_bad)}')

# Verify typed route integration through a separate synthetic provider.
reply = json.loads(subprocess.check_output([args.binary, 'user-details-demo'], timeout=3))
assert reply == dict(kind="ok",code=0,retry_after_ms=0,**{"global":False},response=expect(base)), reply
print("Public User native facade fixture: 1/1")
