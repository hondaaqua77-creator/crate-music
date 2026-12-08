#!/usr/bin/env python3
"""App Store ratings/reviews for CRATE (prints count and each review)."""
import json, os, sys, time, urllib.request
import jwt
API='https://api.appstoreconnect.apple.com/v1'; APP='6830933661'
KEY_ID, ISSUER = os.environ['ASC_KEY_ID'], os.environ['ASC_ISSUER_ID']
def token():
    key=open(os.path.join(os.environ['RUNNER_TEMP'],'keys',f'AuthKey_{KEY_ID}.p8')).read(); now=int(time.time())
    return jwt.encode({'iss':ISSUER,'iat':now,'exp':now+600,'aud':'appstoreconnect-v1'},key,algorithm='ES256',headers={'kid':KEY_ID,'typ':'JWT'})
def get(path):
    r=urllib.request.Request(API+path,headers={'Authorization':'Bearer '+token()}); return json.load(urllib.request.urlopen(r))
d=get(f'/apps/{APP}/customerReviews?limit=200&sort=-createdDate&include=response')
revs=d.get('data',[]); print(f'REVIEWS count={len(revs)}')
for r in revs:
    a=r['attributes']; print(f"REVIEW {a.get('createdDate','')[:10]} {a.get('rating')}★ [{a.get('territory')}] {a.get('title','')} / {(a.get('body') or '').replace(chr(10),' ')[:300]} replied={'yes' if r.get('relationships',{}).get('response',{}).get('data') else 'no'}")
# 星だけの評価（文章なし）は customerReviews に出ないので、公開ストアの数字も出す
try:
    lk=json.load(urllib.request.urlopen(f'https://itunes.apple.com/lookup?id={APP}&country=jp',timeout=20))['results'][0]
    print(f"RATINGS count={lk.get('userRatingCount')} avg={lk.get('averageUserRating')} current_version={lk.get('userRatingCountForCurrentVersion')}")
except Exception as e: print('RATINGS error',e)
