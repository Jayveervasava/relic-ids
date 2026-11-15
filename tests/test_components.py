"""Component tests for RELIC-IDS: flow builder, each behaviour rule, the site baseline,
the dataset model, the hybrid pipeline, the PDF report, the run history and the released
result files.  Run with: python -m pytest -q
"""
import json
import os
import sys

import numpy as np
import pandas as pd
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from scapy.layers.inet import IP, TCP, UDP  # noqa: E402

from relic import baseline, engine, pipeline, report, rules, store  # noqa: E402
from relic.features import extract_pcap, features_from_flows, flows_from_packets  # noqa: E402

LIVE_ARTEFACTS = {"sttl", "dttl", "ct_state_ttl", "swin", "dwin", "stcpb", "dtcpb"}


# ---------------------------------------------------------------- helpers
def pkt(p, t):
    """Build the packet as it would arrive from a capture (lengths and checksums filled in)."""
    p = IP(bytes(p))
    p.time = t
    return p


def flows(packets):
    return features_from_flows(flows_from_packets(packets))


def tcp_session(src, dst, sport, dport, t, payload=b"x" * 40):
    """Complete TCP session: handshake, one request, one reply, FIN."""
    return [pkt(IP(src=src, dst=dst) / TCP(sport=sport, dport=dport, flags="S", seq=100), t),
            pkt(IP(src=dst, dst=src) / TCP(sport=dport, dport=sport, flags="SA", seq=500, ack=101), t + 0.001),
            pkt(IP(src=src, dst=dst) / TCP(sport=sport, dport=dport, flags="A", seq=101, ack=501), t + 0.002),
            pkt(IP(src=src, dst=dst) / TCP(sport=sport, dport=dport, flags="PA", seq=101, ack=501) / payload, t + 0.003),
            pkt(IP(src=dst, dst=src) / TCP(sport=dport, dport=sport, flags="PA", seq=501, ack=141) / payload, t + 0.004),
            pkt(IP(src=src, dst=dst) / TCP(sport=sport, dport=dport, flags="FA", seq=141, ack=541), t + 0.005),
            pkt(IP(src=dst, dst=src) / TCP(sport=dport, dport=sport, flags="FA", seq=541, ack=142), t + 0.006)]


def syn(src, dst, sport, dport, t):
    return pkt(IP(src=src, dst=dst) / TCP(sport=sport, dport=dport, flags="S", seq=1), t)


def rule_names(df, cfg=None):
    return set(rules.run_rules(df, cfg)["rule"])


@pytest.fixture(scope="module")
def demo_flows():
    return extract_pcap(os.path.join(ROOT, "samples", "demo_traffic.pcap"))


@pytest.fixture(scope="module")
def normal_flows():
    return extract_pcap(os.path.join(ROOT, "samples", "demo_baseline_normal.pcap"))


# ---------------------------------------------------------------- flow builder
def test_both_directions_form_one_flow():
    df = flows(tcp_session("10.0.0.5", "10.0.0.9", 40000, 80, 1.0))
    assert len(df) == 1
    r = df.iloc[0]
    assert (r.spkts, r.dpkts) == (4, 3)
    assert r.proto == "tcp" and r.service == "http"


def test_lone_syn_is_half_open_req():
    r = flows([syn("10.0.0.5", "10.0.0.9", 40001, 443, 1.0)]).iloc[0]
    assert r.state == "REQ" and r.dpkts == 0


def test_udp_one_way_and_dns_service():
    p = [pkt(IP(src="10.0.0.5", dst="10.0.0.53") / UDP(sport=5353, dport=53) / (b"q" * 30), 1.0)]
    r = flows(p).iloc[0]
    assert r.proto == "udp" and r.service == "dns" and r.dpkts == 0


def test_feature_table_has_all_dataset_model_inputs():
    df = flows(tcp_session("10.0.0.5", "10.0.0.9", 40002, 22, 1.0))
    missing = engine.missing_features(engine.load("full"), df)
    assert missing == []


# ---------------------------------------------------------------- behaviour rules
def test_port_scan_detected():
    p = [syn("10.0.0.66", "10.0.0.100", 50000 + i, 1 + i, 1.0 + i * 0.01) for i in range(25)]
    assert "Port scan" in rule_names(flows(p))


def test_port_scan_below_threshold_is_ignored():
    p = [syn("10.0.0.66", "10.0.0.100", 50000 + i, 1 + i, 1.0 + i * 0.01) for i in range(19)]
    assert rule_names(flows(p)) == set()


def test_rule_threshold_is_configurable():
    p = [syn("10.0.0.66", "10.0.0.100", 50000 + i, 1 + i, 1.0 + i * 0.01) for i in range(25)]
    assert "Port scan" not in rule_names(flows(p), rules.RuleConfig(scan_ports=30))


def test_host_sweep_detected():
    p = [syn("10.0.0.66", f"10.0.1.{i}", 51000 + i, 22, 1.0 + i * 0.01) for i in range(1, 26)]
    assert "Host sweep" in rule_names(flows(p))


def test_syn_flood_detected():
    p = [syn(f"172.16.{i // 200}.{i % 200 + 1}", "10.0.0.100", 30000 + i, 80, 1.0 + i * 0.005) for i in range(120)]
    assert "SYN flood" in rule_names(flows(p))


def test_udp_flood_detected():
    p = [pkt(IP(src="10.0.0.77", dst="10.0.0.53") / UDP(sport=20000 + i, dport=9999) / (b"u" * 20), 1.0 + i * 0.002)
         for i in range(250)]
    assert "UDP flood" in rule_names(flows(p))


def test_brute_force_detected():
    p = []
    for i in range(35):
        p += tcp_session("10.0.0.88", "10.0.0.100", 41000 + i, 80, 1.0 + i * 0.5)
    assert "Brute force" in rule_names(flows(p))


def test_normal_web_sessions_raise_no_rule():
    p = []
    for i in range(10):
        p += tcp_session(f"10.0.0.{10 + i}", "10.0.0.100", 42000 + i, 443, 1.0 + i)
    assert rule_names(flows(p)) == set()


def test_no_flows_gives_empty_rule_table():
    out = rules.run_rules(pd.DataFrame())
    assert out.empty and list(out.columns) == ["flow_id", "rule", "attack_type", "evidence"]


# ---------------------------------------------------------------- site baseline (Isolation Forest)
def test_baseline_flags_target_share_of_its_own_normal_traffic(normal_flows):
    bl = baseline.fit(normal_flows, fp_target=0.01, seed=0)
    flagged = (baseline.score(bl, normal_flows) >= bl["threshold"]).mean()
    assert flagged <= 0.02


def test_baseline_save_and_load_give_same_scores(normal_flows, tmp_path):
    bl = baseline.fit(normal_flows, fp_target=0.05, seed=1)
    p = tmp_path / "bl.joblib"
    baseline.save(bl, str(p))
    again = baseline.load(str(p))
    assert np.allclose(baseline.score(bl, normal_flows), baseline.score(again, normal_flows))
    assert again["fp_target"] == 0.05


# ---------------------------------------------------------------- dataset model (L3)
def test_live_model_excludes_testbed_artefacts():
    live, full = engine.load("live"), engine.load("full")
    assert len(full["features"]) == 42 and len(live["features"]) == 35
    assert not LIVE_ARTEFACTS & set(live["features"])
    assert LIVE_ARTEFACTS <= set(full["features"])


def test_scores_are_probabilities_and_follow_threshold(demo_flows):
    out = engine.score(demo_flows.head(200), "live", threshold=0.5)
    assert out["attack_prob"].between(0, 1).all()
    assert ((out["attack_prob"] >= 0.5) == (out["verdict"] == "Attack")).all()


def test_explanation_lists_top_features_by_size(demo_flows):
    exp = engine.explain(demo_flows.head(1), "live", top=10)
    assert 0 < len(exp) <= 10
    a = exp["contribution"].abs().values
    assert (a[:-1] >= a[1:]).all()


# ---------------------------------------------------------------- hybrid pipeline
def test_classifier_does_not_vote_by_default(demo_flows):
    bl = baseline.load(os.path.join(ROOT, "models", "baseline_demo.joblib"))
    res = pipeline.analyze_flows(demo_flows, baseline=bl)
    decided = res["rule"].notna() | (res["anomaly_score"] >= bl["threshold"])
    assert ((res["verdict"] == "Attack") == decided).all()
    assert not res["layer"].str.contains("ML").any()


def test_classifier_votes_only_when_asked(demo_flows):
    res = pipeline.analyze_flows(demo_flows, baseline=None, use_ml_in_verdict=True)
    assert res["layer"].str.contains("ML model").any()


def test_summary_counts_match_alerts(demo_flows):
    res = pipeline.analyze_flows(demo_flows, baseline=None)
    s = pipeline.summary(res)
    assert s["flows"] == len(res) and s["alerts"] == int((res.verdict == "Attack").sum())
    assert sum(s["by_type"].values()) == s["alerts"]


def test_every_alert_carries_evidence(demo_flows):
    bl = baseline.load(os.path.join(ROOT, "models", "baseline_demo.joblib"))
    res = pipeline.analyze_flows(demo_flows, baseline=bl)
    alerts = res[res.verdict == "Attack"]
    assert (alerts["evidence"].str.len() > 0).all()
    assert set(alerts["severity"]) <= {"Low", "Medium", "High", "Critical"}


# ---------------------------------------------------------------- report and history
def test_pdf_report_is_valid(demo_flows):
    res = pipeline.analyze_flows(demo_flows, baseline=None)
    pdf = report.build_pdf("demo_traffic.pcap", pipeline.summary(res), res, {"baseline": "none"})
    assert bytes(pdf[:5]) == b"%PDF-" and len(pdf) > 1000


def test_run_history_round_trip(demo_flows, tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DB", str(tmp_path / "h.db"))
    monkeypatch.setattr(store, "RUN_DIR", str(tmp_path / "runs"))
    res = pipeline.analyze_flows(demo_flows, baseline=None)
    rid = store.save_run("demo_traffic.pcap", "pcap", res, {})
    assert rid in set(store.runs()["id"])
    assert len(store.alerts(rid)) == int((res.verdict == "Attack").sum())
    assert len(store.load_run_flows(rid)) == len(res)


# ---------------------------------------------------------------- released result files
def test_released_results_cover_every_configuration():
    r = json.load(open(os.path.join(ROOT, "experiments", "results", "results.json")))
    keys = {(x["dataset"], x["model"], x["seed"]) for x in r["binary"]}
    assert len(keys) == 30   # 2 datasets x 5 learners x 3 seeds


def test_demo_evaluation_file_matches_detector_claims():
    d = json.load(open(os.path.join(ROOT, "experiments", "results", "demo_eval.json")))
    assert d["flows"] == 4123
    per = d["per_scenario"]
    for s in ("Port scan", "DoS floods", "Brute force"):
        assert per[s]["combined"] == 1.0
    assert per["Normal"]["combined"] < 0.07
