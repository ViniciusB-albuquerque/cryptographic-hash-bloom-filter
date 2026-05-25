"""Bloom filter data structure used by the benchmark experiments."""

from collections.abc import Callable, Iterable
from typing import Any

import numpy as np

HashStrategy = Callable[[Any, int, int], Iterable[int]]


class BloomFilter:
    """Probabilistic membership filter backed by a boolean bit array.

    A Bloom filter can return false positives, but never false negatives for
    items added to the same filter using the same hash strategy.
    """

    def __init__(self, size: int, hash_count: int, strategy: HashStrategy) -> None:
        if size <= 0:
            raise ValueError("size must be greater than zero")
        if hash_count <= 0:
            raise ValueError("hash_count must be greater than zero")

        self.size = size
        self.hash_count = hash_count
        self.strategy = strategy
        self.bit_array = np.zeros(size, dtype=bool)

    def add(self, item: Any) -> None:
        """Add an item by setting each position produced by the strategy."""
        for index in self.strategy(item, self.size, self.hash_count):
            self.bit_array[index] = True

    def __contains__(self, item: Any) -> bool:
        """Return whether all hash positions for an item are set."""
        return all(
            self.bit_array[index]
            for index in self.strategy(item, self.size, self.hash_count)
        )

    @property
    def occupancy(self) -> float:
        """Fraction of filter positions that have been set."""
        return float(np.count_nonzero(self.bit_array) / self.size)
