#!/usr/bin/env python3
"""Daily App Store downloads/purchases from Sales Reports (no web login needed).
Prints one line per day: DATE downloads=N updates=N iap=N proceeds=N"""
import csv, gzip, io, json, os, sys, time, datetime, urllib.request, urllib.error
import jwt

API = 'https://api.appstoreconnect.apple.com/v1'
KEY_ID, ISSUER = os.environ['ASC_KEY_ID'], os.environ['ASC_ISSUER_ID']
VENDOR = os.environ.get('ASC_VENDOR', '95108211')
DAYS = int(os.environ.get('DAYS', '10'))


def token():
    key = open(os.path.join(os.environ['RUNNER_TEMP'], 'keys', f'AuthKey_{KEY_ID}.p8')).read()
    now = int(time.time())
    return jwt.encode({'iss': ISSUER, 'iat': now, 'exp': now + 600, 'aud': 'appstoreconnect-v1'},
                      key, algorithm='ES256', headers={'kid': KEY_ID, 'typ': 'JWT'})


def day(d):
    q = (f'/salesReports?filter[frequency]=DAILY&filter[reportType]=SALES&filter[reportSubType]=SUMMARY'
         f'&filter[vendorNumber]={VENDOR}&filter[reportDate]={d}')
    req = urllib.request.Request(API + q, headers={'Authorization': 'Bearer ' + token(), 'Accept': 'application/a-gzip'})
    try:
        raw = urllib.request.urlopen(req).read()
    except urllib.error.HTTPError as e:
        return f'{d} none ({e.code})'
    rows = csv.DictReader(io.StringIO(gzip.decompress(raw).decode()), delimiter='\t')
    dl = up = iap = 0; pr = 0.0
    for r in rows:
        t, u = r.get('Product Type Identifier', ''), int(float(r.get('Units') or 0))
        if t in ('1', '1F', '1T', 'F1'): dl += u
        elif t in ('7', '7F', '7T', 'F7'): up += u
        elif t.startswith('IA') or t in ('FI1',): iap += u
        pr += float(r.get('Developer Proceeds') or 0) * u
    return f'{d} downloads={dl} updates={up} iap={iap} proceeds={pr:.0f}'


today = datetime.date.today()
tot = {'downloads': 0, 'updates': 0, 'iap': 0, 'proceeds': 0}
for i in range(DAYS, 0, -1):
    line = day((today - datetime.timedelta(days=i)).isoformat()); print(line)
    for kv in line.split()[1:]:
        if '=' in kv:
            k, v = kv.split('='); tot[k] += int(v)
print('TOTAL ' + ' '.join(f'{k}={v}' for k, v in tot.items()) + f' days={DAYS}')
