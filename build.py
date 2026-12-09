"""Tide tables. Data: NOAA CO-OPS API (public domain). Rebuild daily. Not for navigation."""
import json, os, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from itertools import groupby
from common import *

API = "https://api.tidesandcurrents.noaa.gov"
DAYS = int(os.getenv("TIDE_DAYS", "7"))
LIMIT = int(os.getenv("MAX_STATIONS", "0"))  # 0 = all

def get(url, tries=3):
    for i in range(tries):
        try: return json.load(urllib.request.urlopen(url, timeout=60))
        except Exception:
            time.sleep(1 + i)
    return None

def stations():
    d = get(f"{API}/mdapi/prod/webapi/stations.json?type=tidepredictions")
    return d["stations"] if d else []

def preds(st):
    b, e = date.today(), date.today() + timedelta(days=DAYS - 1)
    d = get(f"{API}/api/prod/datagetter?product=predictions&application=tide-site&begin_date={b:%Y%m%d}&end_date={e:%Y%m%d}"
            f"&datum=MLLW&station={st['id']}&time_zone=lst_ldt&units=english&interval=hilo&format=json")
    return (st, d["predictions"]) if d and d.get("predictions") else None

def build(results):
    site = Site("Data: NOAA CO-OPS tide predictions, public domain. Heights in feet above MLLW. Predictions only; do not use for navigation. Not affiliated with NOAA.")
    by_state = {}
    for st, p in results:
        s = slug(f"{st['name']}-{st['id']}")
        days = []
        for day, items in groupby(p, key=lambda x: x["t"][:10]):
            days.append((day, ", ".join(f"{'High' if i['type']=='H' else 'Low'} {float(i['v']):.1f} ft at {i['t'][11:]}" for i in items)))
        today = days[0][1] if days else ""
        name, state = st["name"], (st.get("state") or "Other")
        site.page(f"/tides/{s}/", f"Tide Times and Tide Chart for {name}, {state}",
                  f"High and low tide times for {name}, {state} for the next {len(days)} days. Today: {today}", 
                  f"<h1>Tides at {escape(name)}, {escape(state)}</h1><p class='lede'>Station {st['id']}. Times are local.</p>" +
                  table(["Date", "High and low tides"], [(d, t) for d, t in days]))
        by_state.setdefault(state, []).append((name, s))
    for state, lst in by_state.items():
        site.page(f"/state/{slug(state)}/", f"Tide Tables in {state}", f"Tide times for {len(lst)} locations in {state}.",
                  f"<h1>Tide tables in {escape(state)}</h1><ul class=grid>" + "".join(f'<li><a href="/tides/{s}/">{escape(n)}</a></li>' for n, s in sorted(lst)) + "</ul>")
    site.page("/", f"{SITE_NAME}: Tide Tables", "Daily high and low tide times for US coastal locations.",
              "<h1>Tide tables</h1><p class=lede>Choose a state.</p><ul class=grid>" +
              "".join(f'<li><a href="/state/{slug(s)}/">{escape(s)}</a> ({len(l)})</li>' for s, l in sorted(by_state.items())) + "</ul>")
    site.finish()

if __name__ == "__main__":
    sts = stations()[: LIMIT or None]
    with ThreadPoolExecutor(8) as ex: res = [r for r in ex.map(preds, sts) if r]
    print(len(res), "stations with data"); build(res)
