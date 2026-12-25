"""Adapt nonnegative distance arrays and two uniform bins to the Rattle program.

Array distances are computed outside the proof. For positive finite float64
numbers the unsigned bit pattern preserves ordering. Normalize signed zero and
reject NaN and infinity before handing any keys to the verified integer scan.
"""
import os
from pathlib import Path
import subprocess
import numpy as np

BIN = Path(os.environ.get("NEAREST_BIN", str(Path(__file__).parent / "bin" / "nearestlab"))).resolve()
U32 = 2**32 - 1

def _batch(lines):
    out = subprocess.run([str(BIN), *lines], check=True, text=True,
                         capture_output=True).stdout.splitlines()
    if len(out) != len(lines):
        raise ValueError("unexpected number of answers")
    return [int(i) for i in out]

def run(lines):
    group, size = [], 0
    for row in lines:
        if len(row) > 60000:
            raise ValueError("one CLI argument exceeds the chunk size")
        if size + len(row) + 1 > 80000:
            yield from _batch(group)
            group, size = [], 0
        group.append(row)
        size += len(row) + 1
    if group:
        yield from _batch(group)

def first_min(distances):
    """Return the first minimizer for each row of nonnegative finite distances."""
    D = np.ascontiguousarray(distances, dtype=np.float64)
    if D.ndim != 2 or D.shape[1] == 0:
        raise ValueError("expected (n_samples, n_candidates), n_candidates >= 1")
    if not np.isfinite(D).all() or (D < 0).any():
        raise ValueError("distances must be finite and nonnegative")
    # Positive binary64 ordering matches u64 ordering. +0 and -0 tie.
    keys = np.abs(D).view(np.uint64)
    # Limit the size of individual command-line arguments, independent of the
    # size accepted by the verified slice function. Preserve first-on-tie order.
    pos = np.broadcast_to(np.arange(D.shape[1]), D.shape)
    while keys.shape[1] > 1:
        starts = range(0, keys.shape[1], 2048)
        rows = ("min," + ",".join(map(str, row[s:s+2048]))
                for row in keys for s in starts)
        offsets = np.fromiter(run(rows), dtype=np.intp).reshape(len(keys), len(starts))
        winners = offsets + np.array(starts)
        keys = np.take_along_axis(keys, winners, axis=1)
        pos = np.take_along_axis(pos, winners, axis=1)
    return pos[:, 0].copy()

def nearest_point(X, centers):
    """Dense Euclidean comparison. The given centers are held fixed."""
    X, centers = (np.asarray(t, dtype=np.float64) for t in (X, centers))
    if X.ndim != 2 or centers.ndim != 2 or X.shape[1] != centers.shape[1]:
        raise ValueError("incompatible feature dimensions")
    return first_min(np.stack([np.linalg.norm(X - c, axis=1) for c in centers], axis=1))

def impute_one(donors, queries):
    """One-neighbor imputation. Only rows with observed target value and a
    defined nan-euclidean distance can donate. Reject unsupported empty cases.
    """
    from sklearn.metrics.pairwise import nan_euclidean_distances
    donors, queries = (np.asarray(t, dtype=np.float64) for t in (donors, queries))
    d = nan_euclidean_distances(queries, donors)
    out = queries.copy()
    for j in range(out.shape[1]):
        need = np.flatnonzero(np.isnan(queries[:, j]))
        have = np.flatnonzero(np.isfinite(donors[:, j]))
        if not len(need):
            continue
        dist = d[np.ix_(need, have)]
        if not np.isfinite(dist).any(axis=1).all():
            raise ValueError("no donor with an observed value and defined distance")
        for mask in [True, False]:
            take = np.isfinite(dist).all(axis=1) == mask
            if not take.any():
                continue
            if mask:
                out[need[take], j] = donors[have[first_min(dist[take])], j]
            else:
                for i in np.flatnonzero(take):
                    good = np.isfinite(dist[i])
                    pick = first_min(dist[i, good][None, :])[0]
                    out[need[i], j] = donors[have[good][pick], j]
    return out

def uniform_two(train, X):
    """Return 0 or 1 per column, for values on a common integer grid.

    Both inputs are integer matrices in [0, 2**31 - 1]. All training columns
    must have positive range. Values outside the training range go to an end bin.
    """
    train, X = map(np.asarray, (train, X))
    for t in (train, X):
        if t.ndim != 2 or t.dtype.kind not in "iu" or (t < 0).any() or (t > U32//2).any():
            raise ValueError("nonnegative integer matrix required, at most 2**31-1")
    if train.shape[1] != X.shape[1] or not len(train):
        raise ValueError("expected matching numbers of features and nonempty train")
    lo = train.min(axis=0).astype(np.int64)
    span = train.max(axis=0).astype(np.int64) - lo
    if not np.all(span > 0):
        raise ValueError("a constant training feature does not define two bins")
    cmds = (f"bin,{2*int(x)},{2*int(lo[j])},{int(span[j])}"
            for row in X for j, x in enumerate(row))
    return np.fromiter(run(cmds), dtype=np.intp).reshape(X.shape)
