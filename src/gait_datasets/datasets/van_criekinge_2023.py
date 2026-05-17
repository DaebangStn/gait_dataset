from __future__ import annotations

import math
import re
import zipfile
from pathlib import Path

import ezc3d
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from gait_datasets.paths import dataset_data_dir, dataset_output_dir
from gait_datasets.resources import resolve

DATASET = "van-criekinge-et-al-2023"
DATA_DIR = resolve("@ds:vc")
OUT_DIR = dataset_output_dir(DATASET, "step_length_cadence")

ARCHIVES = {
    "able-bodied": dataset_data_dir(DATASET) / "138_HealthyPiG.zip",
    "stroke": dataset_data_dir(DATASET) / "50_StrokePiG.zip",
}

EXTRACTED_DIRS = {
    "able-bodied": DATA_DIR / "healthy",
    "stroke": DATA_DIR / "stroke",
}

OUT_STRIDES = OUT_DIR / "step_length_cadence_by_stride.csv"
OUT_SUBJECTS = OUT_DIR / "step_length_cadence_by_subject.csv"
OUT_GROUPS = OUT_DIR / "step_length_cadence_by_group.csv"
OUT_PNG = OUT_DIR / "step_length_cadence.png"
OUT_SUBJECT_PNG = OUT_DIR / "step_length_cadence_by_subject.png"

COLORS = {
    "able-bodied": "#0072B2",
    "stroke": "#D55E00",
}


def ensure_extracted(group: str) -> Path:
    extracted = EXTRACTED_DIRS[group]
    if extracted.exists():
        return extracted

    archive = ARCHIVES[group]
    if not archive.exists():
        raise FileNotFoundError(f"Missing archive: {archive}")

    extracted.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive) as zf:
        zf.extractall(extracted.parent)
    return extracted


def subject_sort_key(subject: str) -> tuple[str, int]:
    match = re.search(r"(\d+)$", subject)
    return (re.sub(r"\d+$", "", subject), int(match.group(1)) if match else 0)


def iter_dynamic_c3ds(root: Path) -> list[Path]:
    c3ds = []
    for path in root.rglob("*.c3d"):
        if path.stem.lower() == "calibration" or "cal" in path.stem.lower() or path.stem.endswith("(0)"):
            continue
        c3ds.append(path)
    return sorted(c3ds, key=lambda p: (subject_sort_key(p.parent.name), p.name))


def event_times(c3d: dict, side: str) -> list[float]:
    event_params = c3d["parameters"].get("EVENT", {})
    if "LABELS" not in event_params or "CONTEXTS" not in event_params or "TIMES" not in event_params:
        return []

    labels = event_params["LABELS"]["value"]
    contexts = event_params["CONTEXTS"]["value"]
    times = event_params["TIMES"]["value"][1]

    side_times = [
        float(time)
        for label, context, time in zip(labels, contexts, times)
        if label == "Foot Strike" and context == side and math.isfinite(float(time))
    ]
    return sorted(side_times)


def marker_position_x(c3d: dict, marker: str, time_s: float) -> float | None:
    point_labels = c3d["parameters"]["POINT"]["LABELS"]["value"]
    normalized_labels = [label.split(":")[-1] for label in point_labels]
    if marker not in normalized_labels:
        return None

    rate = float(c3d["header"]["points"]["frame_rate"])
    first_frame = int(c3d["header"]["points"]["first_frame"])
    frame = int(round(time_s * rate - first_frame))
    points = c3d["data"]["points"]
    if frame < 0 or frame >= points.shape[2]:
        return None

    value_mm = float(points[0, normalized_labels.index(marker), frame])
    if not math.isfinite(value_mm):
        return None
    return value_mm / 1000.0


def parse_c3d(path: Path, group: str) -> list[dict]:
    c3d = ezc3d.c3d(str(path))
    subject = path.parent.name
    trial = path.stem

    rows = []
    for side, marker in (("Left", "LHEE"), ("Right", "RHEE")):
        strikes = event_times(c3d, side)
        for stride_index, (start_s, stop_s) in enumerate(zip(strikes, strikes[1:]), start=1):
            stride_time_s = stop_s - start_s
            start_x = marker_position_x(c3d, marker, start_s)
            stop_x = marker_position_x(c3d, marker, stop_s)
            if start_x is None or stop_x is None:
                continue

            stride_length_m = abs(stop_x - start_x)
            step_length_m = stride_length_m / 2
            cadence_steps_min = 120 / stride_time_s if stride_time_s > 0 else np.nan
            speed_m_s = stride_length_m / stride_time_s if stride_time_s > 0 else np.nan

            if not (
                0.5 <= stride_time_s <= 3.5
                and 0.05 <= step_length_m <= 1.2
                and 20 <= cadence_steps_min <= 220
            ):
                continue

            rows.append(
                {
                    "group": group,
                    "subject": subject,
                    "trial": trial,
                    "side": side.lower(),
                    "stride_index": stride_index,
                    "stride_time_s": stride_time_s,
                    "stride_length_m": stride_length_m,
                    "step_length_m": step_length_m,
                    "cadence_steps_min": cadence_steps_min,
                    "speed_m_s": speed_m_s,
                    "source_file": str(path.relative_to(DATA_DIR)),
                }
            )
    return rows


def build_dataframe() -> pd.DataFrame:
    rows = []
    for group in ARCHIVES:
        root = ensure_extracted(group)
        for path in iter_dynamic_c3ds(root):
            try:
                rows.extend(parse_c3d(path, group))
            except Exception as exc:
                print(f"skipping {path}: {exc}")
    return pd.DataFrame(rows)


def summarize_subjects(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(["group", "subject"], as_index=False)
        .agg(
            n_strides=("step_length_m", "size"),
            n_trials=("trial", "nunique"),
            speed_m_s=("speed_m_s", "mean"),
            step_length_m=("step_length_m", "mean"),
            step_length_sd=("step_length_m", "std"),
            cadence_steps_min=("cadence_steps_min", "mean"),
            cadence_sd=("cadence_steps_min", "std"),
        )
        .sort_values(["group", "subject"], key=lambda s: s.map(str))
    )


def summarize_groups(subject_summary: pd.DataFrame) -> pd.DataFrame:
    return (
        subject_summary.groupby("group", as_index=False)
        .agg(
            n_subjects=("subject", "nunique"),
            n_strides=("n_strides", "sum"),
            speed_m_s=("speed_m_s", "mean"),
            speed_sd=("speed_m_s", "std"),
            step_length_m=("step_length_m", "mean"),
            step_length_sd=("step_length_m", "std"),
            cadence_steps_min=("cadence_steps_min", "mean"),
            cadence_sd=("cadence_steps_min", "std"),
        )
        .sort_values("group")
    )


def plot_groups(df: pd.DataFrame, subject_summary: pd.DataFrame, group_summary: pd.DataFrame) -> None:
    groups = [group for group in COLORS if group in df["group"].unique()]
    fig, axes = plt.subplots(1, len(groups), figsize=(5.0 * len(groups), 4.8), dpi=180, sharex=True, sharey=True)
    if len(groups) == 1:
        axes = [axes]

    x_min = df["step_length_m"].min() - 0.04
    x_max = df["step_length_m"].max() + 0.04
    y_min = df["cadence_steps_min"].min() - 8
    y_max = df["cadence_steps_min"].max() + 8

    for ax, group in zip(axes, groups):
        strides = df[df["group"] == group]
        subjects = subject_summary[subject_summary["group"] == group]
        group_mean = group_summary[group_summary["group"] == group].iloc[0]

        ax.scatter(
            strides["step_length_m"],
            strides["cadence_steps_min"],
            s=14,
            color="#9AA0A6",
            alpha=0.25,
            linewidths=0,
        )
        ax.scatter(
            subjects["step_length_m"],
            subjects["cadence_steps_min"],
            s=34,
            color=COLORS[group],
            edgecolor="white",
            linewidth=0.5,
            zorder=3,
        )
        ax.scatter(
            [group_mean["step_length_m"]],
            [group_mean["cadence_steps_min"]],
            s=105,
            color="#222222",
            marker="X",
            edgecolor="white",
            linewidth=0.8,
            zorder=4,
        )

        ax.set_title(f"{group} (n={int(group_mean['n_subjects'])})")
        ax.set_xlim(x_min, x_max)
        ax.set_ylim(y_min, y_max)
        ax.grid(True, color="#DADCE0", linewidth=0.7, alpha=0.8)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.set_xlabel("Step length (m)")

    axes[0].set_ylabel("Cadence (steps/min)")
    fig.suptitle("Cadence by step length from C3D foot-strike events", y=0.98)
    fig.tight_layout()
    fig.savefig(OUT_PNG)


def plot_subjects(subject_summary: pd.DataFrame) -> None:
    groups = [group for group in COLORS if group in subject_summary["group"].unique()]
    fig, axes = plt.subplots(1, len(groups), figsize=(5.2 * len(groups), 4.8), dpi=180, sharex=True, sharey=True)
    if len(groups) == 1:
        axes = [axes]

    x_min = subject_summary["step_length_m"].min() - 0.04
    x_max = subject_summary["step_length_m"].max() + 0.04
    y_min = subject_summary["cadence_steps_min"].min() - 8
    y_max = subject_summary["cadence_steps_min"].max() + 8

    for ax, group in zip(axes, groups):
        subjects = subject_summary[subject_summary["group"] == group].copy()
        subjects = subjects.sort_values("subject", key=lambda s: s.map(subject_sort_key))

        ax.scatter(
            subjects["step_length_m"],
            subjects["cadence_steps_min"],
            s=38,
            color=COLORS[group],
            alpha=0.86,
            edgecolor="white",
            linewidth=0.5,
        )
        for _, row in subjects.iterrows():
            label = re.search(r"\d+$", row["subject"])
            ax.annotate(
                label.group(0) if label else row["subject"],
                (row["step_length_m"], row["cadence_steps_min"]),
                xytext=(3, 3),
                textcoords="offset points",
                fontsize=5.8,
                color="#3C4043",
                alpha=0.72,
            )

        ax.set_title(group)
        ax.set_xlim(x_min, x_max)
        ax.set_ylim(y_min, y_max)
        ax.grid(True, color="#DADCE0", linewidth=0.7, alpha=0.8)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.set_xlabel("Step length (m)")

    axes[0].set_ylabel("Cadence (steps/min)")
    fig.suptitle("Cadence by step length per subject", y=0.98)
    fig.tight_layout()
    fig.savefig(OUT_SUBJECT_PNG)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df = build_dataframe()
    if df.empty:
        raise RuntimeError("No valid strides were extracted from the C3D files.")

    subject_summary = summarize_subjects(df)
    group_summary = summarize_groups(subject_summary)

    df.to_csv(OUT_STRIDES, index=False)
    subject_summary.to_csv(OUT_SUBJECTS, index=False)
    group_summary.to_csv(OUT_GROUPS, index=False)
    plot_groups(df, subject_summary, group_summary)
    plot_subjects(subject_summary)

    print(f"strides: {len(df)}")
    print(f"subjects: {subject_summary['subject'].nunique()}")
    print(f"groups: {', '.join(group_summary['group'])}")
    print(f"wrote: {OUT_STRIDES}")
    print(f"wrote: {OUT_SUBJECTS}")
    print(f"wrote: {OUT_GROUPS}")
    print(f"wrote: {OUT_PNG}")
    print(f"wrote: {OUT_SUBJECT_PNG}")


if __name__ == "__main__":
    main()
