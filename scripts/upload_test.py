import requests, json
f='data/0081ZC01048281_679835d.pdf'
url='http://127.0.0.1:8000/upload-pdf'
with open(f,'rb') as fh:
    files={'file': (f.split('/')[-1], fh, 'application/pdf')}
    r=requests.post(url, files=files, timeout=120)
    print('STATUS', r.status_code)
    try:
        print(json.dumps(r.json(), indent=2))
    except Exception as e:
        print('Non-JSON response', r.text)
