"""Metric calculations for Bloom filter experiments."""

import math


def theoretical_false_positive_rate(num_elements: int, size: int, hash_count: int) -> float:
    """Calculate the standard Bloom filter false-positive probability."""
    return (1 - math.exp(-hash_count * num_elements / size)) ** hash_count


def empirical_false_positive_rate(false_positives: int, negative_queries: int) -> float:
    """Calculate the observed rate across known-negative lookups."""
    if negative_queries <= 0:
        raise ValueError("negative_queries must be greater than zero")
    return false_positives / negative_queries


def seconds_to_milliseconds(seconds: float) -> float:
    """Convert seconds to milliseconds for per-operation reporting."""
    return seconds * 1000
