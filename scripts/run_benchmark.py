#!/usr/bin/env python3
"""Run the Bloom filter hash-strategy benchmark from the command line."""

from argparse import ArgumentParser, Namespace
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from bloom_benchmark.experiments import (
    ExperimentConfig,
    build_configs,
    run_benchmark,
)
from bloom_benchmark.hash_strategies import HASH_STRATEGIES
from bloom_benchmark.plots import save_all_plots


def parse_args() -> Namespace:
    """Parse command-line benchmark settings."""
    parser = ArgumentParser(description="Benchmark Bloom filter hash strategies.")
    parser.add_argument(
        "--quick",
        action="store_true",
        help="Run a small smoke-test suite instead of the full notebook protocol.",
    )
    parser.add_argument(
        "--negative-queries",
        type=int,
        default=None,
        help="Override the number of known-negative membership queries per run.",
    )
    return parser.parse_args()


def print_run(config: ExperimentConfig) -> None:
    """Report progress because the complete experiment can take several minutes."""
    print(
        "Executando: "
        f"strategy={config.strategy_name}, n={config.num_elements}, "
        f"k={config.hash_count}, m={config.filter_size}"
    )


def main() -> None:
    """Execute the selected benchmark suite and persist measured artifacts."""
    args = parse_args()
    if args.quick:
        volumes = [1_000, 10_000]
        filter_size = 2**20
        default_queries = 1_000
        mode = "quick"
    else:
        volumes = [100_000, 1_000_000, 10_000_000]
        filter_size = 2**26
        default_queries = 10_000
        mode = "full"

    negative_queries = (
        args.negative_queries
        if args.negative_queries is not None
        else default_queries
    )
    configs = build_configs(
        num_elements=volumes,
        filter_size=filter_size,
        hash_counts=[4, 8],
        strategy_names=HASH_STRATEGIES.keys(),
        negative_queries=negative_queries,
    )

    results = run_benchmark(configs, on_start=print_run)
    results_dir = PROJECT_ROOT / "results"
    figures_dir = PROJECT_ROOT / "figures"
    results_dir.mkdir(parents=True, exist_ok=True)
    csv_path = results_dir / f"benchmark_{mode}.csv"
    results.to_csv(csv_path, index=False)
    figure_paths = save_all_plots(results, figures_dir)

    print(f"\nResultados medidos salvos em: {csv_path.relative_to(PROJECT_ROOT)}")
    print("Graficos salvos em:")
    for path in figure_paths:
        print(f"- {path.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
