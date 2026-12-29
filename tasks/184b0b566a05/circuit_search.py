"""Shared helpers: describe a small circuit-size problem, run min_circuit.c on it, and re-check its answer.

A problem is a list of rows (input assignments, as integers whose bits are the variables), the target's value on
each row, and optionally a group of variable permutations under which rows and target are unchanged.
"""
from __future__ import annotations

import hashlib
import itertools
import os
import subprocess
import tempfile
from dataclasses import dataclass

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "min_circuit.c")


@dataclass(frozen=True)
class Result:
    """Outcome of one search. size is None when no circuit with at most smax gates exists."""

    constant: bool
    size: int | None
    gates: tuple[tuple[str, int, int], ...]
    log: str


def weight(z: int) -> int:
    return bin(z).count("1")


def window_rows(n: int, a: int, b: int) -> list[int]:
    """Inputs of n bits with between a and b ones."""
    return [z for z in range(1 << n) if a <= weight(z) <= b]


def build_binary(words: int = 1) -> str:
    """Compile min_circuit.c for columns of the given number of 64-bit words; returns the binary's path."""
    with open(SOURCE, "rb") as handle:
        digest = hashlib.sha256(handle.read()).hexdigest()[:16]
    out_dir = os.path.join(tempfile.gettempdir(), "min_circuit_build")
    os.makedirs(out_dir, exist_ok=True)
    # Named by the source's contents: file times on the Windows drive are not reliable enough to compare.
    binary = os.path.join(out_dir, f"min_circuit_{digest}_w{words}")
    if not os.path.exists(binary):
        partial = f"{binary}.{os.getpid()}.partial"
        subprocess.run(["gcc", "-O2", f"-DW={words}", "-o", partial, SOURCE], check=True)
        os.replace(partial, binary)
    return binary


def first_pairs(n: int, group: list[tuple[int, ...]] | None) -> list[tuple[int, int]]:
    """One operand pair per orbit of the group: the pair with the smallest (larger, smaller) key of its orbit."""
    pairs = [(u, v) for v in range(n) for u in range(v)]
    if not group:
        return pairs
    chosen = set()
    for u, v in pairs:
        orbit = {tuple(sorted((p[u], p[v]))) for p in group}
        chosen.add(min(orbit, key=lambda pair: (pair[1], pair[0])))
    return sorted(chosen, key=lambda pair: (pair[1], pair[0]))


def problem_text(n: int, rows: list[int], target: list[int], pairs: list[tuple[int, int]],
                 smin: int, smax: int) -> str:
    lines = [f"{n} {len(rows)}"]
    for i in range(n):
        lines.append("".join("1" if (z >> i) & 1 else "0" for z in rows))
    lines.append("".join(str(bit) for bit in target))
    lines.append(str(len(pairs)))
    lines.extend(f"{u} {v}" for u, v in pairs)
    lines.append(f"{smin} {smax}")
    return "\n".join(lines) + "\n"


def evaluate(n: int, rows: list[int], gates: tuple[tuple[str, int, int], ...]) -> list[int]:
    """Value of the circuit's last gate on every row, computed here and not by the C program."""
    out = []
    for z in rows:
        values = [(z >> i) & 1 for i in range(n)]
        for op, u, v in gates:
            values.append(values[u] & values[v] if op == "AND" else values[u] | values[v])
        out.append(values[-1])
    return out


def solve(n: int, rows: list[int], target: list[int], group: list[tuple[int, ...]] | None = None,
          smin: int = 1, smax: int = 12, timeout: float | None = None) -> Result:
    """Smallest AND/OR circuit agreeing with target on rows. Raises if the returned circuit is wrong."""
    words = max(1, (len(rows) + 63) // 64)
    binary = build_binary(words)
    text = problem_text(n, rows, target, first_pairs(n, group), smin, smax)
    done = subprocess.run([binary], input=text, capture_output=True, text=True, check=True, timeout=timeout)
    lines = done.stdout.split("\n")
    if lines[0] == "CONSTANT":
        return Result(True, 0, (), done.stderr)
    if lines[0].startswith("NONE"):
        return Result(False, None, (), done.stderr)
    size = int(lines[0].split()[1])
    if size == 0:
        index = int(lines[1].split()[1])
        assert [(z >> index) & 1 for z in rows] == list(target)
        return Result(False, 0, (), done.stderr)
    gates = tuple((parts[1], int(parts[2]), int(parts[3])) for parts in (line.split() for line in lines[1:1 + size]))
    assert len(gates) == size
    assert evaluate(n, rows, gates) == list(target), "the search returned a circuit that does not compute the target"
    return Result(False, size, gates, done.stderr)


def all_monotone(n: int) -> list[tuple[int, ...]]:
    """Truth tables of all monotone functions of n bits (constants included), built one variable at a time."""
    tables = [(0,), (1,)]
    for _ in range(n):
        tables = [low + high for low in tables for high in tables if all(x <= y for x, y in zip(low, high))]
    return tables


def edge_list(v: int) -> list[tuple[int, int]]:
    return list(itertools.combinations(range(v), 2))


def clique_table(v: int, k: int) -> list[int]:
    """Truth table of 'the graph on v vertices has a k-clique'; bit i of the input is edge number i."""
    edges = edge_list(v)
    masks = []
    for group in itertools.combinations(range(v), k):
        mask = 0
        for i, (x, y) in enumerate(edges):
            if x in group and y in group:
                mask |= 1 << i
        masks.append(mask)
    return [1 if any(z & mask == mask for mask in masks) else 0 for z in range(1 << len(edges))]


def vertex_group(v: int) -> list[tuple[int, ...]]:
    """The relabellings of v vertices, each written as a permutation of the edge numbers."""
    edges = edge_list(v)
    index = {edge: i for i, edge in enumerate(edges)}
    return [tuple(index[tuple(sorted((p[x], p[y])))] for x, y in edges) for p in itertools.permutations(range(v))]
