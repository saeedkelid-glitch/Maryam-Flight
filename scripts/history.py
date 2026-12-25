import requests,datetime,tarfile,gzip,json,tempfile,os
from pathlib import Path
day=datetime.datetime.now(datetime.timezone.utc).date()-datetime.timedelta(days=1)
tag=f"v{day:%Y.%m.%d}-planes-readsb-prod-0"
url=f"https://api.github.com/repos/adsblol/globe_history_{day.year}/releases/tags/{tag}"
r=requests.get(url,timeout=30);r.raise_for_status()
assets=sorted((a for a in r.json()["assets"] if ".tar." in a["name"]),key=lambda a:a["name"])
if not assets: raise RuntimeError("Archive parts unavailable")
with tempfile.TemporaryFile() as tmp:
    for a in assets:
        with requests.get(a["browser_download_url"],stream=True,timeout=120) as response:
            response.raise_for_status()
            for chunk in response.iter_content(1024*1024): tmp.write(chunk)
    tmp.seek(0)
    with tarfile.open(fileobj=tmp,mode="r|*") as archive:
        for member in archive:
            if not member.isfile() or "73504a" not in member.name.lower(): continue
            raw=archive.extractfile(member).read()
            data=json.loads(gzip.decompress(raw) if raw[:2]==b"\x1f\x8b" else raw)
            if str(data.get("r","")).upper()!="EP-TBJ": continue
            Path("aircraft-history.json").write_text(json.dumps({"source":"adsb.lol / ODbL 1.0","date":str(day),"data":data}))
            break
        else: print("No matching aircraft in daily archive")
