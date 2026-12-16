#!/usr/bin/env python3
"""App Store release helper (App Store Connect API).

  meta    : create the version named VERSION (if missing) in "prepare for submission" and set the
            Japanese metadata from app/store/meta (name, subtitle, keywords, description, what's new, promo).
  attach  : attach the newest VALID build of VERSION to that version and set manual release.
  submit  : create a review submission with that version and submit it.
  release : publish a version that passed review and waits for manual release.
  cancel  : cancel the pending (WAITING_FOR_REVIEW) review submission so a new build can be attached.
Env: ASC_KEY_ID, ASC_ISSUER_ID, RUNNER_TEMP, VERSION (e.g. 1.0.2), optional ASC_APP_ID.
"""
import json, os, sys, time, urllib.request, urllib.error
from pathlib import Path
import jwt

API='https://api.appstoreconnect.apple.com/v1'; TMP=os.environ['RUNNER_TEMP']
KEY_ID, ISSUER = os.environ['ASC_KEY_ID'], os.environ['ASC_ISSUER_ID']
APP_ID=os.environ.get('ASC_APP_ID','6830933661'); VERSION=os.environ['VERSION']
META=Path(__file__).resolve().parents[1]/'store'/'meta'

def token():
    key=open(os.path.join(TMP,'keys',f'AuthKey_{KEY_ID}.p8')).read(); now=int(time.time())
    return jwt.encode({'iss':ISSUER,'iat':now,'exp':now+900,'aud':'appstoreconnect-v1'},key,algorithm='ES256',headers={'kid':KEY_ID,'typ':'JWT'})
def call(m,p,b=None):
    r=urllib.request.Request(p if p.startswith('http') else API+p,method=m,data=json.dumps(b).encode() if b is not None else None,
        headers={'Authorization':'Bearer '+token(),'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(r) as x: d=x.read(); return json.loads(d) if d else {}
    except urllib.error.HTTPError as e: print('::error::',m,p,e.code,e.read().decode(errors='replace')[:800]); raise

def version():
    for v in call('GET',f'/apps/{APP_ID}/appStoreVersions?filter[platform]=IOS&limit=10')['data']:
        if v['attributes']['versionString']==VERSION: return v
    return None

def meta():
    v=version()
    if not v:
        # 取り下げた版（未公開・編集可）があれば、新しい番号に付け替えて使う（Appleは編集中の版を1つしか持てない）
        ed=[x for x in call('GET',f'/apps/{APP_ID}/appStoreVersions?filter[platform]=IOS&limit=10')['data'] if x['attributes'].get('appStoreState') in ('PREPARE_FOR_SUBMISSION','DEVELOPER_REJECTED','REJECTED','METADATA_REJECTED')]
        if ed:
            v=ed[0]; old=v['attributes']['versionString']
            call('PATCH',f"/appStoreVersions/{v['id']}",{'data':{'type':'appStoreVersions','id':v['id'],'attributes':{'versionString':VERSION}}}); print('renamed version',old,'->',VERSION)
    if not v:
        v=call('POST','/appStoreVersions',{'data':{'type':'appStoreVersions','attributes':{'platform':'IOS','versionString':VERSION,'releaseType':'MANUAL'},
            'relationships':{'app':{'data':{'type':'apps','id':APP_ID}}}}})['data']; print('created version',VERSION)
    m=json.load(open(META/'meta.json')); desc=open(META/'description.txt').read().strip()
    loc=next((l for l in call('GET',f"/appStoreVersions/{v['id']}/appStoreVersionLocalizations")['data'] if l['attributes']['locale']=='ja'),None)
    attrs={'description':desc,'keywords':m['keywords'],'whatsNew':m['whatsNew'],'promotionalText':m['promotionalText']}
    if loc: call('PATCH',f"/appStoreVersionLocalizations/{loc['id']}",{'data':{'type':'appStoreVersionLocalizations','id':loc['id'],'attributes':attrs}})
    else: call('POST','/appStoreVersionLocalizations',{'data':{'type':'appStoreVersionLocalizations','attributes':dict(locale='ja',**attrs),
            'relationships':{'appStoreVersion':{'data':{'type':'appStoreVersions','id':v['id']}}}}})
    print('version metadata set')
    for info in call('GET',f'/apps/{APP_ID}/appInfos')['data']:
        if info['attributes'].get('appStoreState') in ('PREPARE_FOR_SUBMISSION','DEVELOPER_REJECTED','REJECTED','METADATA_REJECTED','WAITING_FOR_REVIEW','READY_FOR_DISTRIBUTION','READY_FOR_SALE',None) or True:
            for l in call('GET',f"/appInfos/{info['id']}/appInfoLocalizations")['data']:
                if l['attributes']['locale']=='ja':
                    try:
                        call('PATCH',f"/appInfoLocalizations/{l['id']}",{'data':{'type':'appInfoLocalizations','id':l['id'],'attributes':{'name':m['name'],'subtitle':m['subtitle']}}})
                        print('name/subtitle set on appInfo',info['id'])
                    except Exception: print('::warning::could not set name on appInfo',info['id'])

    en=m.get('en')
    if en:
        a2={'description':en['description'],'keywords':en['keywords'],'whatsNew':en['whatsNew'],'supportUrl':'https://hondaaqua77-creator.github.io/crate-music/support/'}
        le=next((l for l in call('GET',f"/appStoreVersions/{v['id']}/appStoreVersionLocalizations")['data'] if l['attributes']['locale']=='en-US'),None)
        try:
            if le: call('PATCH',f"/appStoreVersionLocalizations/{le['id']}",{'data':{'type':'appStoreVersionLocalizations','id':le['id'],'attributes':a2}})
            else: call('POST','/appStoreVersionLocalizations',{'data':{'type':'appStoreVersionLocalizations','attributes':dict(locale='en-US',**{k:v2 for k,v2 in a2.items() if k!='whatsNew'}),
                'relationships':{'appStoreVersion':{'data':{'type':'appStoreVersions','id':v['id']}}}}})
            print('en-US version metadata set')
        except Exception: print('::warning::en-US version localization failed')
        for info in call('GET',f'/apps/{APP_ID}/appInfos')['data']:
            ls=call('GET',f"/appInfos/{info['id']}/appInfoLocalizations")['data']; l=next((x for x in ls if x['attributes']['locale']=='en-US'),None)
            try:
                if l: call('PATCH',f"/appInfoLocalizations/{l['id']}",{'data':{'type':'appInfoLocalizations','id':l['id'],'attributes':{'name':en['name'],'subtitle':en['subtitle']}}})
                else: call('POST','/appInfoLocalizations',{'data':{'type':'appInfoLocalizations','attributes':{'locale':'en-US','name':en['name'],'subtitle':en['subtitle']},
                    'relationships':{'appInfo':{'data':{'type':'appInfos','id':info['id']}}}}})
                print('en-US name/subtitle set on appInfo',info['id'])
            except Exception: print('::warning::en-US appInfo failed',info['id'])

def attach():
    v=version(); assert v, 'version missing'
    builds=call('GET',f'/builds?filter[app]={APP_ID}&filter[preReleaseVersion.version]={VERSION}&filter[processingState]=VALID&sort=-uploadedDate&limit=1')['data']
    assert builds, 'no processed build for '+VERSION
    b=builds[0]; call('PATCH',f"/appStoreVersions/{v['id']}/relationships/build",{'data':{'type':'builds','id':b['id']}})
    print('attached build',b['attributes']['version'])

def submit():
    v=version(); assert v
    op=call('GET',f'/reviewSubmissions?filter[app]={APP_ID}&filter[platform]=IOS&filter[state]=READY_FOR_REVIEW&limit=5')['data']
    sub=op[0] if op else call('POST','/reviewSubmissions',{'data':{'type':'reviewSubmissions','attributes':{'platform':'IOS'},'relationships':{'app':{'data':{'type':'apps','id':APP_ID}}}}})['data']
    call('POST','/reviewSubmissionItems',{'data':{'type':'reviewSubmissionItems','relationships':{'reviewSubmission':{'data':{'type':'reviewSubmissions','id':sub['id']}},
        'appStoreVersion':{'data':{'type':'appStoreVersions','id':v['id']}}}}})
    call('PATCH',f"/reviewSubmissions/{sub['id']}",{'data':{'type':'reviewSubmissions','id':sub['id'],'attributes':{'submitted':True}}})
    print('submitted',VERSION,'submission',sub['id'])

def promo():
    # プロモーションテキストは公開中の版でも審査なしで変更できる
    v=version(); assert v, 'version missing'; m=json.load(open(META/'meta.json'))
    loc=next((l for l in call('GET',f"/appStoreVersions/{v['id']}/appStoreVersionLocalizations")['data'] if l['attributes']['locale']=='ja'),None); assert loc
    call('PATCH',f"/appStoreVersionLocalizations/{loc['id']}",{'data':{'type':'appStoreVersionLocalizations','id':loc['id'],'attributes':{'promotionalText':m['promotionalText']}}})
    print('promo set on',VERSION)

def release():
    v=version(); assert v, 'version missing'; st=v['attributes'].get('appStoreState')
    assert st=='PENDING_DEVELOPER_RELEASE', f'{VERSION} is {st}, not waiting for release'
    call('POST','/appStoreVersionReleaseRequests',{'data':{'type':'appStoreVersionReleaseRequests','relationships':{'appStoreVersion':{'data':{'type':'appStoreVersions','id':v['id']}}}}})
    print('released',VERSION)

def cancel():
    subs=call('GET',f'/apps/{APP_ID}/reviewSubmissions?filter[platform]=IOS&filter[state]=WAITING_FOR_REVIEW,READY_FOR_REVIEW,UNRESOLVED_ISSUES&limit=5')['data']
    assert subs, 'no pending submission'
    for sub in subs:
        items=call('GET',f"/reviewSubmissions/{sub['id']}/items?include=appStoreVersion,appCustomProductPageVersion")['data']
        if not any((it.get('relationships',{}).get('appStoreVersion',{}).get('data')) for it in items):
            print('skip (no app version in it)',sub['id']);continue
        call('PATCH',f"/reviewSubmissions/{sub['id']}",{'data':{'type':'reviewSubmissions','id':sub['id'],'attributes':{'canceled':True}}})
        print('canceled submission',sub['id'],sub['attributes'].get('state'))

if __name__=='__main__':
    {'meta':meta,'attach':attach,'submit':submit,'cancel':cancel,'release':release,'promo':promo}[sys.argv[1]]()
