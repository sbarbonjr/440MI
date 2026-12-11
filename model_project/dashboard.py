"""Operator view: score a simulated batch and check input drift.

    streamlit run dashboard.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent / "src"))

from batchguard.baseline import rule_label
from batchguard import synth_sensors
from batchguard.data import LABELS, add_probe_error, healthy_batch, inject_fault
from batchguard.features import FEATURES, batch_features
from batchguard.monitor import drift_report, read_log
from batchguard.registry import load_production

st.set_page_config(page_title="BatchGuard", layout="wide")
st.title("BatchGuard: end-of-batch check")
st.caption("Educational prototype on simulated data. It supports a decision and controls no equipment.")

try:
    model, meta = load_production()
except FileNotFoundError as exc:
    st.error(str(exc))
    st.stop()

injected = st.selectbox("Injected condition", LABELS)
seed = int(st.number_input("Batch seed", value=1, step=1, min_value=1))
synth_sensors.rng = np.random.default_rng(10_000 + seed)
rng = np.random.default_rng(seed)
batch = add_probe_error(inject_fault(healthy_batch(), injected, rng), rng)

features = batch_features(batch)
label = str(model.predict(pd.DataFrame([features], columns=list(FEATURES)))[0])
left, right = st.columns(2)
left.metric(f"Model {meta['version']}", label)
right.metric("Fixed rules", rule_label(features))
st.line_chart(batch.reset_index(drop=True)["T"])

st.subheader("Input drift on logged predictions")
st.json(drift_report(meta["reference"], read_log()))
