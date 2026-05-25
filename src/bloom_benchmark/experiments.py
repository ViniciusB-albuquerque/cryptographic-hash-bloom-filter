"""Configurable experiment execution for Bloom filter strategies."""

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from itertools import product
import time

import pandas as pd

from .bloom_filter import BloomFilter, HashStrategy
from .hash_strategies import HASH_STRATEGIES
from .metrics import (
    empirical_false_positive_rate,
    seconds_to_milliseconds,
    theoretical_false_positive_rate,
)


@dataclass(frozen=True)
class ExperimentConfig:
    """Inputs for one benchmark run."""

    num_elements: int
    filter_size: int
    hash_count: int
    strategy_name: str
    negative_queries: int = 10_000

    def __post_init__(self) -> None:
        for name, value in (
            ("num_elements", self.num_elements),
            ("filter_size", self.filter_size),
            ("hash_count", self.hash_count),
            ("negative_queries", self.negative_queries),
        ):
            if value <= 0:
                raise ValueError(f"{name} must be greater than zero")
        if self.strategy_name not in HASH_STRATEGIES:
            raise ValueError(f"unknown hash strategy: {self.strategy_name}")


def run_experiment(
    config: ExperimentConfig,
    strategy: HashStrategy | None = None,
) -> dict[str, float | int | str]:
    """Insert items, query absent items and return measured metrics."""
    selected_strategy = strategy or HASH_STRATEGIES[config.strategy_name]
    bloom_filter = BloomFilter(
        config.filter_size,
        config.hash_count,
        selected_strategy,
    )

    insertion_start = time.perf_counter()
    for item in range(1, config.num_elements + 1):
        bloom_filter.add(str(item))
    insertion_seconds = time.perf_counter() - insertion_start

    false_positives = 0
    query_start = time.perf_counter()
    for item in range(
        config.num_elements + 1,
        config.num_elements + config.negative_queries + 1,
    ):
        if str(item) in bloom_filter:
            false_positives += 1
    query_seconds = time.perf_counter() - query_start

    insertion_mean_seconds = insertion_seconds / config.num_elements
    query_mean_seconds = query_seconds / config.negative_queries
    empirical_rate = empirical_false_positive_rate(
        false_positives, config.negative_queries
    )
    theoretical_rate = theoretical_false_positive_rate(
        config.num_elements, config.filter_size, config.hash_count
    )

    return {
        "strategy": config.strategy_name,
        "n": config.num_elements,
        "k": config.hash_count,
        "m": config.filter_size,
        "negative_queries": config.negative_queries,
        "insertion_seconds": insertion_seconds,
        "insertion_mean_ms": seconds_to_milliseconds(insertion_mean_seconds),
        "query_seconds": query_seconds,
        "query_mean_ms": seconds_to_milliseconds(query_mean_seconds),
        "false_positives": false_positives,
        "empirical_false_positive_rate": empirical_rate,
        "empirical_false_positive_percent": empirical_rate * 100,
        "theoretical_false_positive_rate": theoretical_rate,
        "theoretical_false_positive_percent": theoretical_rate * 100,
        "occupancy": bloom_filter.occupancy,
    }


def build_configs(
    num_elements: Iterable[int],
    filter_size: int,
    hash_counts: Iterable[int],
    strategy_names: Iterable[str],
    negative_queries: int,
) -> list[ExperimentConfig]:
    """Build all combinations requested for a benchmark suite."""
    return [
        ExperimentConfig(n, filter_size, k, strategy_name, negative_queries)
        for strategy_name, n, k in product(
            strategy_names, num_elements, hash_counts
        )
    ]


def run_benchmark(
    configs: Iterable[ExperimentConfig],
    on_start: Callable[[ExperimentConfig], None] | None = None,
) -> pd.DataFrame:
    """Execute a suite of configurations and return one row per run."""
    results = []
    for config in configs:
        if on_start is not None:
            on_start(config)
        results.append(run_experiment(config))
    return pd.DataFrame(results)
