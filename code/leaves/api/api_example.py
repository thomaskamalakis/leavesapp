import requests
from datetime import date
URL = 'http://localhost:30081/api/auth/'
data = {'username' : 'admin',
        'password' : 'hua123##'}

response = requests.post(URL, data = data)
reponse_json = response.json()
token = reponse_json['token']

URL = 'http://localhost:30081/api/leaves/'
headers={'Authorization' : 'Token ' + token}
d = date(2025,5,26).isoformat()

payload={'usernames' : ['darth'], 'from_date' : d, 'to_date' : d}
res = requests.get(URL,headers = headers, params = payload)
print(res.text)

results = res.json()
print(results)
