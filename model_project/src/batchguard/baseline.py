"""Fixed rules: what the plant could do without machine learning."""


def rule_label(f: dict) -> str:
    if f["missing_T_fraction"] > 0:
        return "sensor_dropout"
    if f["heatup_T_end"] < 70.0:
        return "slow_heatup"
    if f["hold_T_mean"] < 71.0:
        return "hold_undershoot"
    if f["hold_T_mean"] > 73.0:
        return "sensor_drift"
    return "nominal"
