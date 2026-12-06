from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import plotly.express as px
import pandas as pd

def make_visualizations(df, output_root):
    output_root = Path(output_root)
    static_dir = output_root / "static"
    animation_dir = output_root / "animations"
    static_dir.mkdir(parents=True, exist_ok=True)
    animation_dir.mkdir(parents=True, exist_ok=True)

    # 1. Distribution of recorded heart rates
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(df["heart_rate"], bins=20, edgecolor="black")
    ax.set(title="Distribution of Heart Rate During Recovery", xlabel="Heart rate (BPM)", ylabel="Observation count")
    fig.tight_layout()
    fig.savefig(static_dir / "heart_rate_histogram.png", dpi=160)
    plt.close(fig)

    # 2. Recovery-time versus heart-rate relationship
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(df["recovery_time"], df["heart_rate"], alpha=0.65)
    ax.set(title="Heart Rate Across Recovery Time", xlabel="Recovery time (seconds)", ylabel="Heart rate (BPM)")
    fig.tight_layout()
    fig.savefig(static_dir / "recovery_scatter.png", dpi=160)
    plt.close(fig)

    # 3. Heart-rate comparison by participant
    fig, ax = plt.subplots(figsize=(9, 5))
    groups = [g["heart_rate"].to_numpy() for _, g in df.groupby("participant")]
    labels = [str(k) for k, _ in df.groupby("participant")]
    ax.boxplot(groups, labels=labels, showfliers=True)
    ax.set(title="Recovery Heart Rate by Participant", xlabel="Participant", ylabel="Heart rate (BPM)")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(static_dir / "participant_boxplot.png", dpi=160)
    plt.close(fig)

    # Plotly animation 1: cumulative recovery observations over elapsed recovery time.
    ordered = df.sort_values("recovery_time").copy()
    ordered["frame"] = ordered["recovery_time"].round().astype(int).astype(str)
    fig1 = px.scatter(
        ordered, x="recovery_time", y="heart_rate", color="participant",
        animation_frame="frame", hover_data=["timestamp"],
        title="Animated Recovery Observations",
        labels={"recovery_time": "Recovery time (seconds)", "heart_rate": "Heart rate (BPM)", "participant": "Participant"}
    )
    fig1.update_layout(xaxis_range=[float(df.recovery_time.min()), float(df.recovery_time.max())],
                       yaxis_range=[max(0, float(df.heart_rate.min()) - 10), float(df.heart_rate.max()) + 10])
    fig1.write_html(animation_dir / "recovery_progression.html", include_plotlyjs=True)

    # Plotly animation 2: participant-group progression through sorted observations.
    grouped = df.sort_values(["participant", "recovery_time"]).copy()
    grouped["observation_step"] = grouped.groupby("participant").cumcount() + 1
    fig2 = px.line(
        grouped, x="recovery_time", y="heart_rate", color="participant",
        animation_frame="observation_step", markers=True,
        title="Animated Participant Recovery Comparison",
        labels={"recovery_time": "Recovery time (seconds)", "heart_rate": "Heart rate (BPM)", "participant": "Participant"}
    )
    fig2.update_layout(xaxis_range=[float(df.recovery_time.min()), float(df.recovery_time.max())],
                       yaxis_range=[max(0, float(df.heart_rate.min()) - 10), float(df.heart_rate.max()) + 10])
    fig2.write_html(animation_dir / "participant_comparison.html", include_plotlyjs=True)

    return {
        "graphs": ["heart_rate_histogram.png", "recovery_scatter.png", "participant_boxplot.png"],
        "animations": ["recovery_progression.html", "participant_comparison.html"],
    }
