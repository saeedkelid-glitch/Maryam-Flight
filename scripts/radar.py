import requests,json,datetime
out={"updated":datetime.datetime.now(datetime.timezone.utc).isoformat(),"sources":[]}
for name,url in [("adsb.fi","https://opendata.adsb.fi/api/v2/registration/EP-TBJ"),("adsb.lol","https://api.adsb.lol/v2/reg/EP-TBJ")]:
    try:
        r=requests.get(url,timeout=20);r.raise_for_status()
        j=r.json()
        out["sources"].append({"name":name,"ok":True,"ac":[a for a in (j.get("ac") or []) if str(a.get("r","")).upper()=="EP-TBJ"]})
    except Exception as e:
        out["sources"].append({"name":name,"ok":False,"error":str(e)})
with open("radar.json","w") as f:json.dump(out,f)
