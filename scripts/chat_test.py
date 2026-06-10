import requests, json
url='http://127.0.0.1:8000/chat'
payload={'query':'is report normal','use_rag':True}
try:
    r=requests.post(url,json=payload,timeout=60)
    print('STATUS', r.status_code)
    print(json.dumps(r.json(), indent=2))
except Exception as e:
    print('ERROR', e)
