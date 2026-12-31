"""Offline synthetic authentication correlation. No live systems contacted."""
import argparse,json
from datetime import datetime,timedelta

def correlate(events,threshold=5,window=300):
    if threshold < 1 or window < 1: raise ValueError('positive threshold/window required')
    parsed=[]
    for e in events:
        t=datetime.fromisoformat(e['time'].replace('Z','+00:00'))
        if t.tzinfo is None: raise ValueError('timezone required')
        if e['result'] not in ('failure','success'): raise ValueError('unknown result')
        parsed.append((t,e))
    pending={};alerts=[];seen=set()
    for t,e in sorted(parsed,key=lambda x:x[0]):
        if e['id'] in seen: continue
        seen.add(e['id'])
        key=(e['user'],e['source'])
        recent=[x for x in pending.get(key,[]) if t-x[0]<=timedelta(seconds=window)]
        if e['result']=='failure': recent.append((t,e['id']))
        elif len(recent)>=threshold:
            alerts.append({'user':key[0],'source':key[1],'success_id':e['id'],'failure_ids':[x[1] for x in recent],'time':e['time'],'disposition':'investigate; not proof of compromise'})
            recent=[]
        pending[key]=recent
    return alerts

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('events');ap.add_argument('--threshold',type=int,default=5);ap.add_argument('--window',type=int,default=300);a=ap.parse_args()
    with open(a.events) as f: events=[json.loads(line) for line in f if line.strip()]
    print(json.dumps(correlate(events,a.threshold,a.window),indent=2))
