from __future__ import annotations

import re
from pathlib import Path

import ezc3d
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from gait_datasets.paths import dataset_data_dir, dataset_output_dir

DATASET = "schreiber-2019-gait"
DATA_ROOT = (
    dataset_data_dir(DATASET)
    / "c3d"
    / "A multimodal dataset of human gait at different walking speeds"
)
OUT_DIR = dataset_output_dir(DATASET, "step_length_cadence")

CONDITION_LABELS = {
    "C1": "C1: 0-0.4 m/s",
    "C2": "C2: 0.4-0.8 m/s",
    "C3": "C3: 0.8-1.2 m/s",
    "C4": "C4: usual",
    "C5": "C5: fast",
}


def event_times_seconds(c3d: ezc3d.c3d) -> list[dict[str, object]]:
    event = c3d["parameters"].get("EVENT")
    if not event or "TIMES" not in event:
        return []

    labels = list(event["LABELS"]["value"])
    contexts = list(event["CONTEXTS"]["value"])
    times = np.asarray(event["TIMES"]["value"], dtype=float)
    seconds = times[0] * 60.0 + times[1]

    events: list[dict[str, object]] = []
    for label, context, second in zip(labels, contexts, seconds):
        if not np.isfinite(second):
            continue
        events.append(
            {
                "label": str(label),
                "context": str(context),
                "time_s": float(second),
            }
        )
    return sorted(events, key=lambda item: item["time_s"])


def marker_position_at(points: np.ndarray, marker_index: int, time_s: float, rate: float) -> np.ndarray:
    frame_float = time_s * rate
    frame0 = int(np.floor(frame_float))
    frame1 = min(frame0 + 1, points.shape[2] - 1)
    frame0 = max(frame0, 0)
    alpha = frame_float - frame0
    return (1.0 - alpha) * points[:3, marker_index, frame0] + alpha * points[:3, marker_index, frame1]


def subject_condition_trial(path: Path) -> tuple[str, str, int] | None:
    match = re.match(r"(?P<subject>\d{7})_(?P<condition>C[1-5])_(?P<trial>\d+)\.c3d$", path.name)
    if not match:
        return None
    return match.group("subject"), match.group("condition"), int(match.group("trial"))


def compute_trial(path: Path) -> list[dict[str, object]]:
    parsed = subject_condition_trial(path)
    if parsed is None:
        return []
    subject, condition, trial = parsed

    c3d = ezc3d.c3d(str(path))
    labels = list(c3d["parameters"]["POINT"]["LABELS"]["value"])
    rate = float(c3d["parameters"]["POINT"]["RATE"]["value"][0])
    points = np.asarray(c3d["data"]["points"], dtype=float)

    try:
        left_heel = labels.index("L_FCC")
        right_heel = labels.index("R_FCC")
    except ValueError:
        return []

    heel_mid = (points[:3, left_heel, :] + points[:3, right_heel, :]) / 2.0
    horizontal_ranges = np.nanmax(heel_mid[:2], axis=1) - np.nanmin(heel_mid[:2], axis=1)
    progression_axis = int(np.nanargmax(horizontal_ranges))

    foot_strikes = [
        event
        for event in event_times_seconds(c3d)
        if "foot strike" in str(event["label"]).lower()
        and str(event["context"]).lower() in {"left", "right"}
    ]
    foot_strikes = sorted(foot_strikes, key=lambda event: float(event["time_s"]))
    if len(foot_strikes) < 2:
        return []

    rows: list[dict[str, object]] = []
    for previous, current in zip(foot_strikes[:-1], foot_strikes[1:]):
        previous_side = str(previous["context"]).lower()
        current_side = str(current["context"]).lower()
        if previous_side == current_side:
            continue

        step_time = float(current["time_s"]) - float(previous["time_s"])
        if not (0.2 <= step_time <= 2.5):
            continue

        current_idx = left_heel if current_side == "left" else right_heel
        opposite_idx = right_heel if current_side == "left" else left_heel
        current_pos = marker_position_at(points, current_idx, float(current["time_s"]), rate)
        opposite_pos = marker_position_at(points, opposite_idx, float(current["time_s"]), rate)
        step_length_m = abs(current_pos[progression_axis] - opposite_pos[progression_axis]) / 1000.0

        if not (0.05 <= step_length_m <= 2.5):
            continue

        rows.append(
            {
                "subject": subject,
                "condition": condition,
                "condition_label": CONDITION_LABELS[condition],
                "trial": trial,
                "side": current_side,
                "step_time_s": step_time,
                "cadence_steps_min": 60.0 / step_time,
                "step_length_m": step_length_m,
                "file": str(path),
            }
        )
    return rows


def plot_overall(df: pd.DataFrame, out_path: Path) -> None:
    colors = {
        "C1": "#4C78A8",
        "C2": "#59A14F",
        "C3": "#F28E2B",
        "C4": "#B07AA1",
        "C5": "#E15759",
    }
    fig, ax = plt.subplots(figsize=(9, 6.5), dpi=180)
    for condition, group in df.groupby("condition", sort=True):
        ax.scatter(
            group["cadence_steps_min"],
            group["step_length_m"],
            s=22,
            alpha=0.55,
            color=colors.get(condition),
            label=CONDITION_LABELS[condition],
            edgecolors="none",
        )
    ax.set_xlabel("Cadence (steps/min)")
    ax.set_ylabel("Step length (m)")
    ax.set_title("Schreiber 2019: Step Length vs Cadence")
    ax.grid(True, color="#dddddd", linewidth=0.7)
    ax.legend(frameon=False, markerscale=1.5)
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def plot_by_subject(df: pd.DataFrame, out_path: Path) -> None:
    subject_summary = (
        df.groupby(["subject", "condition"], as_index=False)
        .agg(
            cadence_steps_min=("cadence_steps_min", "mean"),
            step_length_m=("step_length_m", "mean"),
        )
        .sort_values(["subject", "condition"])
    )

    subjects = sorted(subject_summary["subject"].unique())
    cmap = plt.get_cmap("tab20")
    fig, ax = plt.subplots(figsize=(10, 7), dpi=180)
    for idx, subject in enumerate(subjects):
        group = subject_summary[subject_summary["subject"] == subject]
        ax.plot(
            group["cadence_steps_min"],
            group["step_length_m"],
            marker="o",
            linewidth=1.2,
            markersize=4,
            alpha=0.85,
            color=cmap(idx % 20),
            label=subject,
        )
    ax.set_xlabel("Mean cadence (steps/min)")
    ax.set_ylabel("Mean step length (m)")
    ax.set_title("Schreiber 2019: Condition Means by Subject")
    ax.grid(True, color="#dddddd", linewidth=0.7)
    ax.legend(frameon=False, fontsize=7, ncol=3)
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, object]] = []
    for path in sorted(DATA_ROOT.rglob("*_C[1-5]_*.c3d")):
        rows.extend(compute_trial(path))

    if not rows:
        raise RuntimeError("No gait steps were extracted from C3D files.")

    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "schreiber_step_length_cadence.csv", index=False)

    summary = (
        df.groupby("condition")
        .agg(
            n_steps=("step_length_m", "size"),
            n_subjects=("subject", "nunique"),
            cadence_mean=("cadence_steps_min", "mean"),
            cadence_sd=("cadence_steps_min", "std"),
            step_length_mean=("step_length_m", "mean"),
            step_length_sd=("step_length_m", "std"),
        )
        .reset_index()
    )
    summary["condition_label"] = summary["condition"].map(CONDITION_LABELS)
    summary.to_csv(OUT_DIR / "schreiber_step_length_cadence_summary.csv", index=False)

    plot_overall(df, OUT_DIR / "step_length_cadence.png")
    plot_by_subject(df, OUT_DIR / "step_length_cadence_by_subject.png")

    print(f"Extracted {len(df)} steps from {df['file'].nunique()} C3D files.")
    print(summary.to_string(index=False))
    print(f"Wrote outputs to {OUT_DIR}")


if __name__ == "__main__":
    main()
