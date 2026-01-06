from __future__ import annotations

from collections.abc import Sequence


def plot_usage_series(
    labels: Sequence[str],
    chatgpt_values: Sequence[int],
    claude_values: Sequence[int],
    total_values: Sequence[int],
    output_path: str,
    title: str,
) -> None:
    import matplotlib.pyplot as plt

    try:
        import seaborn as sns
    except ModuleNotFoundError:
        sns = None

    if sns is not None:
        sns.set_theme(style="whitegrid")

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(labels, chatgpt_values, label="ChatGPT", marker="o")
    ax.plot(labels, claude_values, label="Claude", marker="o")
    ax.plot(labels, total_values, label="Total", marker="o")
    ax.set_title(title)
    ax.set_xlabel("Time")
    ax.set_ylabel("Count")
    ax.legend()
    ax.tick_params(axis="x", labelrotation=45)
    fig.tight_layout()
    fig.savefig(output_path, dpi=200)
    plt.close(fig)
