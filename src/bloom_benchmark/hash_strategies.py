"""Hash strategies extracted from the benchmark notebook."""

import hashlib
from typing import Any

import xxhash as xxhash_library
from Crypto.Hash import RIPEMD160


def md5_sha1(item: Any, filter_size: int, num_hashes: int) -> list[int]:
    """Generate indices from MD5 and SHA-1 digests, as in the notebook."""
    item_text = str(item)
    indices = []

    for seed in range(num_hashes):
        seeded_item = (item_text + str(seed)).encode("utf-8")
        md5_value = int(hashlib.md5(seeded_item).hexdigest(), 16)
        sha1_value = int(hashlib.sha1(seeded_item).hexdigest(), 16)
        indices.append((md5_value + seed * sha1_value) % filter_size)

    return indices


def xxhash(item: Any, filter_size: int, num_hashes: int) -> list[int]:
    """Generate indices with seeded xxHash XXH3 64-bit hashes."""
    item_bytes = str(item).encode("utf-8")
    return [
        xxhash_library.xxh3_64(item_bytes, seed=seed).intdigest() % filter_size
        for seed in range(num_hashes)
    ]


def ripemd160(item: Any, filter_size: int, num_hashes: int) -> list[int]:
    """Generate indices with RIPEMD-160 double hashing."""
    item_bytes = str(item).encode("utf-8")

    first_hash = RIPEMD160.new(item_bytes + b"0").hexdigest()
    second_hash = RIPEMD160.new(item_bytes + b"1").hexdigest()
    first_value = int(first_hash, 16)
    second_value = int(second_hash, 16)

    return [
        (first_value + seed * second_value) % filter_size
        for seed in range(num_hashes)
    ]


HASH_STRATEGIES = {
    "md5_sha1": md5_sha1,
    "xxhash": xxhash,
    "ripemd160": ripemd160,
}
