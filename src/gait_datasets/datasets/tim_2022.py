from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy.io as sio

from gait_datasets.paths import dataset_output_dir
from gait_datasets.resources import resolve

DATASET = "tim-2022-biomechanics"
SUMMARY_MAT = resolve("@ds:tim/analysis/Wsoft_27-Jan-2023.mat")
OUT_DIR = dataset_output_dir(DATASET, "step_length_cadence")
OUT_CSV = OUT_DIR / "step_length_cadence_by_trial.csv"
OUT_PNG = OUT_DIR / "step_length_cadence.png"
OUT_SUBJECT_CSV = OUT_DIR / "step_length_cadence_by_subject.csv"
OUT_SUBJECT_PNG = OUT_DIR / "step_length_cadence_by_subject.png"

TRIAL_CONDITIONS = {
    "constant step length": [1, 4, 7, 12, 15, 31],
    "constant step frequency": [3, 6, 9, 10, 13, 33],
    "fixed speed": [17, 18, 19, 20, 21, 22, 23, 24, 25],
    "preferred walking": [2, 5, 8, 11, 14, 16, 32],
}

COLORS = {
    "constant step length": "#0072B2",
    "constant step frequency": "#D55E00",
    "fixed speed": "#009E73",
    "preferred walking": "#CC79A7",
}


def trial_condition(trial: int) -> str:
    for condition, trials in TRIAL_CONDITIONS.items():
        if trial in trials:
            return condition
    return "excluded"


def build_dataframe() -> pd.DataFrame:
    mat = sio.loadmat(SUMMARY_MAT)
    stride_time = mat["Tstride"]
    speeds = mat["vwalks"].ravel()

    rows = []
    for trial_idx in range(stride_time.shape[0]):
        trial = trial_idx + 1
        condition = trial_condition(trial)
        if condition == "excluded":
            continue
        for subject_idx in range(stride_time.shape[1]):
            for leg_idx, leg in enumerate(("left", "right")):
                t_stride = stride_time[trial_idx, subject_idx, leg_idx]
                if not np.isfinite(t_stride):
                    continue
                speed = speeds[trial_idx]
                rows.append(
                    {
                        "trial": trial,
                        "condition": condition,
                        "subject": subject_idx + 1,
                        "leg": leg,
                        "speed_m_s": speed,
                        "stride_time_s": t_stride,
                        "step_time_s": t_stride / 2,
                        "step_length_m": speed * t_stride / 2,
                        "cadence_steps_min": 120 / t_stride,
                    }
                )
    return pd.DataFrame(rows)


def summarize(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(["trial", "condition"], as_index=False)
        .agg(
            n=("cadence_steps_min", "size"),
            speed_m_s=("speed_m_s", "mean"),
            step_length_m=("step_length_m", "mean"),
            step_length_sd=("step_length_m", "std"),
            cadence_steps_min=("cadence_steps_min", "mean"),
            cadence_sd=("cadence_steps_min", "std"),
        )
        .sort_values(["condition", "speed_m_s", "trial"])
    )


def summarize_subjects(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby(["trial", "condition", "subject"], as_index=False)
        .agg(
            n_legs=("leg", "size"),
            speed_m_s=("speed_m_s", "mean"),
            step_length_m=("step_length_m", "mean"),
            cadence_steps_min=("cadence_steps_min", "mean"),
        )
        .sort_values(["condition", "subject", "step_length_m"])
    )


def plot(df: pd.DataFrame, summary: pd.DataFrame) -> None:
    conditions = list(TRIAL_CONDITIONS)
    fig, axes = plt.subplots(2, 2, figsize=(9.0, 6.8), dpi=180, sharex=True, sharey=True)
    axes = axes.ravel()

    x_min = df["step_length_m"].min() - 0.04
    x_max = df["step_length_m"].max() + 0.04
    y_min = df["cadence_steps_min"].min() - 8
    y_max = df["cadence_steps_min"].max() + 8

    for ax, condition in zip(axes, conditions):
        obs = df[df["condition"] == condition]
        means = summary[summary["condition"] == condition]

        ax.scatter(
            obs["step_length_m"],
            obs["cadence_steps_min"],
            s=15,
            color="#9AA0A6",
            alpha=0.24,
            linewidths=0,
        )
        ax.scatter(
            means["step_length_m"],
            means["cadence_steps_min"],
            s=42,
            color=COLORS[condition],
            edgecolor="white",
            linewidth=0.6,
            zorder=3,
        )
        for _, row in means.iterrows():
            ax.annotate(
                str(int(row["trial"])),
                (row["step_length_m"], row["cadence_steps_min"]),
                xytext=(4, 4),
                textcoords="offset points",
                fontsize=7,
                color=COLORS[condition],
            )

        ax.set_title(condition)
        ax.set_xlim(x_min, x_max)
        ax.set_ylim(y_min, y_max)
        ax.grid(True, color="#DADCE0", linewidth=0.7, alpha=0.8)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    for ax in axes[2:]:
        ax.set_xlabel("Step length (m)")
    for ax in axes[::2]:
        ax.set_ylabel("Cadence (steps/min)")

    fig.suptitle("Cadence by step length", y=0.98)
    fig.tight_layout()
    fig.savefig(OUT_PNG)


def plot_subjects(subject_summary: pd.DataFrame) -> None:
    conditions = list(TRIAL_CONDITIONS)
    subjects = sorted(subject_summary["subject"].unique())
    cmap = plt.get_cmap("tab10")
    subject_colors = {subject: cmap((subject - 1) % 10) for subject in subjects}

    fig, axes = plt.subplots(2, 2, figsize=(10.0, 7.2), dpi=180, sharex=True, sharey=True)
    axes = axes.ravel()

    x_min = subject_summary["step_length_m"].min() - 0.04
    x_max = subject_summary["step_length_m"].max() + 0.04
    y_min = subject_summary["cadence_steps_min"].min() - 8
    y_max = subject_summary["cadence_steps_min"].max() + 8

    for ax, condition in zip(axes, conditions):
        condition_data = subject_summary[subject_summary["condition"] == condition]
        for subject in subjects:
            subject_data = condition_data[condition_data["subject"] == subject].sort_values(
                "step_length_m"
            )
            if subject_data.empty:
                continue
            ax.plot(
                subject_data["step_length_m"],
                subject_data["cadence_steps_min"],
                marker="o",
                markersize=4,
                linewidth=1.2,
                alpha=0.86,
                color=subject_colors[subject],
                label=f"S{subject}",
            )

        ax.set_title(condition)
        ax.set_xlim(x_min, x_max)
        ax.set_ylim(y_min, y_max)
        ax.grid(True, color="#DADCE0", linewidth=0.7, alpha=0.8)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    for ax in axes[2:]:
        ax.set_xlabel("Step length (m)")
    for ax in axes[::2]:
        ax.set_ylabel("Cadence (steps/min)")

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="center right", frameon=False, title="Subject")
    fig.suptitle("Cadence by step length per subject", y=0.98)
    fig.tight_layout(rect=(0, 0, 0.92, 1))
    fig.savefig(OUT_SUBJECT_PNG)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df = build_dataframe()
    summary = summarize(df)
    subject_summary = summarize_subjects(df)
    summary.to_csv(OUT_CSV, index=False)
    subject_summary.to_csv(OUT_SUBJECT_CSV, index=False)
    plot(df, summary)
    plot_subjects(subject_summary)
    print(f"observations: {len(df)}")
    print(f"trials: {summary['trial'].nunique()}")
    print(f"wrote: {OUT_CSV}")
    print(f"wrote: {OUT_PNG}")
    print(f"wrote: {OUT_SUBJECT_CSV}")
    print(f"wrote: {OUT_SUBJECT_PNG}")


if __name__ == "__main__":
    main()
