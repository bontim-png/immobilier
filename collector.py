import csv, json, os, re, sys, time, traceback
from datetime import datetime, timezone
from pathlib import Path
import lbc

OUT = Path("output")
OUT.mkdir(exist_ok=True)
URL = os.getenv("LEBONCOIN_SEARCH_URL") or "https://www.leboncoin.fr/recherche?category=9&locations=d_47"
LIMIT = min(max(int(os.getenv("MAX_RESULTS", "35")), 1), 35)
PAGES = min(max(int(os.getenv("PAGES", "1")), 1), 3)
if not re.search(r"(?:[?&])category=9(?:&|$)", URL) or re.search(r"(?:[?&])category=10(?:&|$)", URL):
    raise SystemExit("Safety check: URL must select category=9 (sales), not category=10 (rentals).")

def plain(x):
    if x is None or isinstance(x, (str,int,float,bool)): return x
    if isinstance(x,dict): return {str(k):plain(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)): return [plain(v) for v in x]
    for name in ("model_dump","dict"):
        fn=getattr(x,name,None)
        if callable(fn):
            try: return plain(fn())
            except Exception: pass
    if hasattr(x,"__dict__"): return {k:plain(v) for k,v in vars(x).items() if not k.startswith("_")}
    return str(x)

def image_links(obj, found):
    if isinstance(obj,dict):
        for v in obj.values(): image_links(v,found)
    elif isinstance(obj,list):
        for v in obj: image_links(v,found)
    elif isinstance(obj,str) and obj.startswith("http") and ("img.leboncoin.fr" in obj or re.search(r"\.(jpg|jpeg|png|webp)(\?|$)",obj,re.I)):
        found.add(obj)

def main():
    started=datetime.now(timezone.utc).isoformat()
    print("Starting sale-only search:",URL)
    client=lbc.Client()
    rows=[]; errors=[]
    for page in range(1,PAGES+1):
        try:
            result=client.search(url=URL,page=page,limit=LIMIT)
            ads=getattr(result,"ads",[]) or []
            print(f"Page {page}: {len(ads)} ads")
            for ad in ads:
                item=plain(ad)
                if not isinstance(item,dict): item={"raw":item}
                photos=set(); image_links(item,photos)
                item["_collector"]={"transaction":"sale","category":9,"photo_urls_detected":sorted(photos),"retrieved_at":datetime.now(timezone.utc).isoformat()}
                rows.append(item)
            time.sleep(8)
        except Exception as exc:
            errors.append(f"page {page}: {type(exc).__name__}: {exc}")
            print("ERROR:",errors[-1])
            if "403" in str(exc) or "Forbidden" in str(exc):
                print("Access denied; stopping without attempting a bypass.")
                break
    unique=[]; seen=set()
    for item in rows:
        key=str(item.get("list_id") or item.get("id") or item.get("url") or json.dumps(item,sort_keys=True,ensure_ascii=False))
        if key not in seen: seen.add(key); unique.append(item)
    with (OUT/"listings.json").open("w",encoding="utf-8") as f: json.dump(unique,f,ensure_ascii=False,indent=2)
    cols=["id","list_id","subject","price","url","first_publication_date","location","owner_type","photo_urls"]
    with (OUT/"listings.csv").open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=cols,extrasaction="ignore"); writer.writeheader()
        for item in unique:
            row=dict(item); row["photo_urls"]=" | ".join(item.get("_collector",{}).get("photo_urls_detected",[]))
            if isinstance(row.get("location"),(dict,list)): row["location"]=json.dumps(row["location"],ensure_ascii=False)
            writer.writerow(row)
    summary={"started_at":started,"finished_at":datetime.now(timezone.utc).isoformat(),"status":"completed_with_errors" if errors else "completed","search_url":URL,"transaction":"sale_only","department":"47","pages":PAGES,"limit_per_page":LIMIT,"unique_ads":len(unique),"errors":errors}
    with (OUT/"summary.json").open("w",encoding="utf-8") as f: json.dump(summary,f,ensure_ascii=False,indent=2)
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    if errors and not unique: sys.exit(1)

if __name__=="__main__":
    try: main()
    except Exception: traceback.print_exc(); sys.exit(1)
