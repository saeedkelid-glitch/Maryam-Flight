import json, datetime, re
import requests
from bs4 import BeautifulSoup
rows=[]
errors=[]
for mode in ('departures','arrivals'):
    url=f'https://www.avionio.com/en/airport/NJF/{mode}'
    try:
        r=requests.get(url,timeout=25)
        r.raise_for_status()
        soup=BeautifulSoup(r.text,'html.parser')
        for tr in soup.select('tr'):
            t=' '.join(tr.stripped_strings)
            # Only accept explicitly dated, unambiguous rows.
            date=re.search(r'\b20\d{2}-\d{2}-\d{2}\b',t)
            flight=re.search(r'\b(?:TBN|HH)\s*(\d{3,5})\b',t,re.I)
            airports=set(re.findall(r'\b(?:MHD|IKA|THR|KIH|SYZ|IFN)\b',t))
            if date and flight and len(airports)==1:
                other=airports.pop()
                a,b=('NJF',other) if mode=='departures' else (other,'NJF')
                rows.append(dict(date=date.group(),num=flight.group(1),from_=a,to=b,text=t,source=url))
    except Exception as e:
        errors.append(mode+': '+str(e))
for row in rows:
    row['from']=row.pop('from_')
with open('flights.json','w',encoding='utf-8') as f:
    json.dump(dict(updated=datetime.datetime.now(datetime.timezone.utc).isoformat(),rows=rows,message='داده‌های قابل تطبیق: '+str(len(rows)) if rows else 'اطلاعات قابل تطبیق تأیید نشد',errors=errors),f,ensure_ascii=False)
