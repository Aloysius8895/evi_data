import json,sys,os
from datetime import datetime,timezone,timedelta
SRC=r"c:\maven\Trading\Evidence Mining\dephi_agent\research\20261202_rhine-kaub\sources\pegelonline_30d"
def load(name,p):
    fn=os.path.join(SRC,f"{name}_{p}.json")
    try:
        d=json.load(open(fn,encoding='utf-8'))
    except Exception as e:
        return {}
    if not isinstance(d,list): return {}
    return {datetime.fromisoformat(x['timestamp']).astimezone(timezone.utc):x['value'] for x in d}
