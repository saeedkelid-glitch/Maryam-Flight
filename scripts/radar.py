import requests,json,datetime,os
out={"updated":datetime.datetime.now(datetime.timezone.utc).isoformat(),"sources":[]}
for name,url in [("adsb.fi","https://opendata.adsb.fi/api/v2/registration/EP-TBJ"),("adsb.lol","https://api.adsb.lol/v2/reg/EP-TBJ")]:
    try:
        r=requests.get(url,timeout=20);r.raise_for_status()
        j=r.json()
        out["sources"].append({"name":name,"ok":True,"ac":[a for a in (j.get("ac") or []) if str(a.get("r","")).upper()=="EP-TBJ"]})
    except Exception as e:
        out["sources"].append({"name":name,"ok":False,"error":str(e)})
try:
    with open("radar.json") as f: previous=json.load(f)
except (OSError,ValueError): previous={}
out["last_seen"]=previous.get("last_seen")
out["last_ground"]=previous.get("last_ground")
candidates=[(a,src["name"]) for src in out["sources"] for a in src.get("ac",[]) if isinstance(a.get("seen"),(int,float)) and 0<=a["seen"]<120]
if candidates:
    a,source=min(candidates,key=lambda x:x[0]["seen"])
    observed=(datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(seconds=a["seen"])).isoformat()
    record={"aircraft":a,"source":source,"observedAt":observed}
    out["last_seen"]=record
    if a.get("alt_baro")=="ground": out["last_ground"]=record
with open("radar.json","w") as f:json.dump(out,f)

