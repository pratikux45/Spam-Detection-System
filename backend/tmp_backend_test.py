import json
import urllib.request
import urllib.error

BASE_URL = "http://127.0.0.1:5000"

endpoints = ["/health", "/history", "/samples", "/stats", "/ml-metrics"]
for ep in endpoints:
    try:
        with urllib.request.urlopen(BASE_URL + ep) as r:
            text = r.read().decode('utf-8')
            print(ep, r.status, text[:180].replace('\n',' '))
    except urllib.error.HTTPError as e:
        print(ep, e.code, e.read().decode('utf-8'))
    except Exception as exc:
        print(ep, 'ERR', exc)

print('\nTesting /predict with valid payload')
data = json.dumps({'message': 'Free prize'}).encode('utf-8')
req = urllib.request.Request(BASE_URL + '/predict', data=data, headers={'Content-Type': 'application/json'})
with urllib.request.urlopen(req) as r:
    print('/predict', r.status, r.read().decode('utf-8'))

print('\nTesting /predict with invalid JSON')
try:
    bad = b'{"message": "Free prize"'
    req = urllib.request.Request(BASE_URL + '/predict', data=bad, headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req) as r:
        print('/predict invalid', r.status, r.read().decode('utf-8'))
except urllib.error.HTTPError as e:
    print('/predict invalid', e.code, e.read().decode('utf-8'))
