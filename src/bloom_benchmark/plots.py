"""Plot generation for measured benchmark results."""

import os
from pathlib import Path
import tempfile

# Keep command-line execution functional in read-only home-directory setups.
os.environ.setdefault(
    "MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "bloom_benchmark_matplotlib")
)
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def save_insertion_time_bars(results: pd.DataFrame, output_dir: Path) -> list[Path]:
    """Save total insertion-time comparison bar charts, one for each k."""
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = []

    for hash_count in sorted(results["k"].unique()):
        selected = results[results["k"] == hash_count]
        plot_table = selected.pivot(
            index="n", columns="strategy", values="insertion_seconds"
        )
        axes = plot_table.plot(kind="bar", figsize=(10, 6))
        axes.set_title(f"Tempo total de insercao por estrategia - k = {hash_count}")
        axes.set_xlabel("Elementos inseridos (n)")
        axes.set_ylabel("Tempo total de insercao (s)")
        axes.legend(title="Estrategia")
        axes.grid(axis="y")
        plt.xticks(rotation=0)
        plt.tight_layout()

        path = output_dir / f"insertion_time_k{hash_count}.png"
        plt.savefig(path, dpi=150)
        plt.close()
        paths.append(path)

    return paths


def save_mean_insertion_time_lines(results: pd.DataFrame, output_dir: Path) -> list[Path]:
    """Save mean insertion-time scaling charts, one for each k."""
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = []

    for hash_count in sorted(results["k"].unique()):
        selected = results[results["k"] == hash_count]
        plt.figure(figsize=(10, 6))
        for strategy_name in selected["strategy"].unique():
            strategy_results = selected[selected["strategy"] == strategy_name]
            plt.plot(
                strategy_results["n"],
                strategy_results["insertion_mean_ms"],
                marker="o",
                label=strategy_name,
            )
        plt.title(f"Tempo medio por insercao vs volume - k = {hash_count}")
        plt.xlabel("Elementos inseridos (n)")
        plt.ylabel("Tempo medio por insercao (ms)")
        plt.xscale("log")
        plt.legend(title="Estrategia")
        plt.grid(True)
        plt.tight_layout()

        path = output_dir / f"insertion_mean_k{hash_count}.png"
        plt.savefig(path, dpi=150)
        plt.close()
        paths.append(path)

    return paths


def save_false_positive_comparison(results: pd.DataFrame, output_dir: Path) -> Path:
    """Save a chart comparing empirical and theoretical false-positive rates."""
    output_dir.mkdir(parents=True, exist_ok=True)
    labels = [
        f"{row.strategy}\nn={row.n}, k={row.k}"
        for row in results.itertuples(index=False)
    ]
    positions = range(len(results))

    plt.figure(figsize=(max(10, len(results) * 0.7), 6))
    plt.plot(
        positions,
        results["empirical_false_positive_percent"],
        marker="o",
        label="Empirica",
    )
    plt.plot(
        positions,
        results["theoretical_false_positive_percent"],
        marker="o",
        label="Teorica",
    )
    plt.xticks(list(positions), labels, rotation=45, ha="right")
    plt.title("Taxa de falsos positivos: observada vs teorica")
    plt.ylabel("Taxa de falsos positivos (%)")
    plt.legend()
    plt.grid(axis="y")
    plt.tight_layout()

    path = output_dir / "false_positive_comparison.png"
    plt.savefig(path, dpi=150)
    plt.close()
    return path


def save_all_plots(results: pd.DataFrame, output_dir: Path) -> list[Path]:
    """Generate all standard benchmark figures."""
    paths = save_insertion_time_bars(results, output_dir)
    paths.extend(save_mean_insertion_time_lines(results, output_dir))
    paths.append(save_false_positive_comparison(results, output_dir))
    return paths
