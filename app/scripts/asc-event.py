#!/usr/bin/env python3
"""App Store in-app event helper. STEP=create: make (or update) the draft event from app/store/event/event.json
and upload its images (EVENT_CARD 1920x1080, EVENT_DETAILS_PAGE 1080x1920). STEP=submit: send the event to review.
STEP=status: print events and their states."""
import json, os, time, hashlib, urllib.request, urllib.error
from pathlib import Path
import jwt
API='https://api.appstoreconnect.apple.com/v1'; TMP=os.environ['RUNNER_TEMP']
KEY_ID, ISSUER = os.environ['ASC_KEY_ID'], os.environ['ASC_ISSUER_ID']; APP_ID=os.environ.get('ASC_APP_ID','6830933661')
D=Path(__file__).resolve().parents[1]/'store'/'event'; E=json.load(open(D/'event.json')); STEP=os.environ.get('STEP','status')
def token():
    key=open(os.path.join(TMP,'keys',f'AuthKey_{KEY_ID}.p8')).read(); now=int(time.time())
    return jwt.encode({'iss':ISSUER,'iat':now,'exp':now+900,'aud':'appstoreconnect-v1'},key,algorithm='ES256',headers={'kid':KEY_ID,'typ':'JWT'})
def call(m,p,b=None):
    r=urllib.request.Request(API+p,method=m,data=json.dumps(b).encode() if b is not None else None,headers={'Authorization':'Bearer '+token(),'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(r) as x: d=x.read(); return json.loads(d) if d else {}
    except urllib.error.HTTPError as e: print('::error::',m,p,e.code,e.read().decode(errors='replace')[:1500]); raise
def events(): return call('GET',f'/apps/{APP_ID}/appEvents?limit=50')['data']
def find(): return next((e for e in events() if e['attributes']['referenceName']==E['referenceName']),None)
def sched(): return [{'territories':E['territories'],'publishStart':E['publishStart'],'eventStart':E['eventStart'],'eventEnd':E['eventEnd']}]
def upload(loc_id,kind,fn):
    for s in call('GET',f'/appEventLocalizations/{loc_id}/appEventScreenshots')['data']:
        if s['attributes'].get('appEventAssetType')==kind: call('DELETE',f"/appEventScreenshots/{s['id']}")
    data=(D/fn).read_bytes()
    s=call('POST','/appEventScreenshots',{'data':{'type':'appEventScreenshots','attributes':{'fileName':fn,'fileSize':len(data),'appEventAssetType':kind},
        'relationships':{'appEventLocalization':{'data':{'type':'appEventLocalizations','id':loc_id}}}}})['data']
    for op in s['attributes']['uploadOperations']:
        part=data[op['offset']:op['offset']+op['length']]
        req=urllib.request.Request(op['url'],method=op['method'],data=part,headers={h['name']:h['value'] for h in op['requestHeaders']})
        urllib.request.urlopen(req).read()
    call('PATCH',f"/appEventScreenshots/{s['id']}",{'data':{'type':'appEventScreenshots','id':s['id'],'attributes':{'uploaded':True}}})
    print('uploaded',kind,fn)
def create():
    a={'referenceName':E['referenceName'],'badge':E['badge'],'purpose':E['purpose'],'primaryLocale':'ja','priority':'NORMAL','territorySchedules':sched(),'deepLink':E['deepLink'],'purchaseRequirement':E['purchaseRequirement']}
    ev=find()
    if ev: call('PATCH',f"/appEvents/{ev['id']}",{'data':{'type':'appEvents','id':ev['id'],'attributes':{k:v for k,v in a.items() if k!='referenceName'}}}); print('updated event',ev['id'])
    else: ev=call('POST','/appEvents',{'data':{'type':'appEvents','attributes':a,'relationships':{'app':{'data':{'type':'apps','id':APP_ID}}}}})['data']; print('created event',ev['id'])
    locs=call('GET',f"/appEvents/{ev['id']}/localizations")['data']; ja=next((l for l in locs if l['attributes']['locale']=='ja'),None); t=E['ja']
    if ja: call('PATCH',f"/appEventLocalizations/{ja['id']}",{'data':{'type':'appEventLocalizations','id':ja['id'],'attributes':t}})
    else: ja=call('POST','/appEventLocalizations',{'data':{'type':'appEventLocalizations','attributes':dict(locale='ja',**t),'relationships':{'appEvent':{'data':{'type':'appEvents','id':ev['id']}}}}})['data']
    upload(ja['id'],'EVENT_CARD','card_1920x1080.png'); upload(ja['id'],'EVENT_DETAILS_PAGE','details_1080x1920.png')
    print('EVENT_STATE',call('GET',f"/appEvents/{ev['id']}")['data']['attributes'].get('eventState'))
def submit():
    ev=find(); assert ev,'event missing'
    open_=[x for x in call('GET',f'/reviewSubmissions?filter[app]={APP_ID}&filter[platform]=IOS&filter[state]=READY_FOR_REVIEW&limit=5')['data']]
    sub=open_[0] if open_ else call('POST','/reviewSubmissions',{'data':{'type':'reviewSubmissions','attributes':{'platform':'IOS'},'relationships':{'app':{'data':{'type':'apps','id':APP_ID}}}}})['data']
    call('POST','/reviewSubmissionItems',{'data':{'type':'reviewSubmissionItems','relationships':{'reviewSubmission':{'data':{'type':'reviewSubmissions','id':sub['id']}},'appEvent':{'data':{'type':'appEvents','id':ev['id']}}}}})
    call('PATCH',f"/reviewSubmissions/{sub['id']}",{'data':{'type':'reviewSubmissions','id':sub['id'],'attributes':{'submitted':True}}}); print('submitted event',ev['id'])
def status():
    for e in events(): print('EVENT',e['attributes']['referenceName'],e['attributes'].get('eventState'))
{'create':create,'submit':submit,'status':status}[STEP]()
