"""Score the three detection layers on the bundled demo capture.  Run: python experiments/code/eval_demo.py"""
import sys, os, json, time
ROOT=sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,ROOT)
import pandas as pd, numpy as np
from relic.features import extract_pcap
from relic import pipeline, baseline as bl
t=time.time(); flows=extract_pcap(os.path.join(ROOT,'samples','demo_traffic.pcap')); te=time.time()-t
B=bl.load(os.path.join(ROOT,'models','baseline_demo.joblib'))
res=pipeline.analyze_flows(flows, baseline=B)
def truth(ip):
    if ip=="192.168.56.66": return "Port scan"
    if ip=="192.168.56.77" or ip.startswith("172.16."): return "DoS floods"
    if ip=="192.168.56.88": return "Brute force"
    return "Normal"
res["truth"]=res.srcip.map(truth)
rule=res["rule"].notna(); anom=res["anomaly_score"]>=B["threshold"]; ml=res["ml_verdict"]=="Attack"; comb=res["verdict"]=="Attack"
rows={}
for s in ["Normal","Port scan","DoS floods","Brute force"]:
    m=res.truth==s
    rows[s]=dict(flows=int(m.sum()),L3_ml_only=float(ml[m].mean()),L1_rules=float(rule[m].mean()),L2_baseline=float(anom[m].mean()),combined=float(comb[m].mean()))
gt=pd.read_csv(os.path.join(ROOT,'samples','demo_ground_truth.csv'))
from scapy.all import rdpcap
npk=len(rdpcap(os.path.join(ROOT,'samples','demo_traffic.pcap')))
a=res[res.verdict=="Attack"].copy(); a["rule_name"]=a["rule"].fillna("Site baseline")
inc=[]
for (rn,t,sev),g in a.groupby(["rule_name","attack_type","severity"]):
    ev=[e.split("; Unusual")[0] for e in g["evidence"] if isinstance(e,str)]
    inc.append(dict(detector=rn,attack_type=t,severity=sev,flows=int(len(g)),sources=int(g.srcip.nunique()),
                    targets=sorted(g.dstip.unique().tolist())[:3],evidence=ev[0] if ev else ""))
inc.sort(key=lambda d:-d["flows"])
sev_counts={k:int(v) for k,v in a["severity"].value_counts().items()}
out=dict(incidents=inc,severity_counts=sev_counts,alerts=int(len(a)),packets=npk,flows=int(len(flows)),extract_seconds=te,baseline_threshold=float(B["threshold"]),per_scenario=rows,ground_truth_rows=int(len(gt)))
json.dump(out,open(sys.argv[2] if len(sys.argv)>2 else os.path.join(ROOT,"experiments","results","demo_eval.json"),"w"),indent=1); print(json.dumps(out,indent=1))
