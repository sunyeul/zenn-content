"""Compare selected operations, not predictive accuracy. Python 3.12."""
import os
for env in ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"]:
    os.environ[env] = "1"
import json
import sys
import numpy as np
import sklearn
from sklearn.cluster import KMeans
from sklearn.datasets import load_iris, load_wine
from sklearn.impute import KNNImputer
from sklearn.model_selection import StratifiedKFold
from sklearn.neighbors import NearestCentroid
from sklearn.preprocessing import KBinsDiscretizer
from nearest import first_min, impute_one, nearest_point, uniform_two, run

SEED = 452
def check(data, scale):
    X, y = data(return_X_y=True)
    code = np.rint(X*scale).astype(np.int64)
    if not np.array_equal(code / scale, X):
        raise ValueError("inexact decimal grid")
    res = {}
    def score(name, a, b):
        assert np.shape(a) == np.shape(b)
        item = res.setdefault(name, dict(match=0, total=0))
        item["match"] += int(np.count_nonzero(a == b))
        item["total"] += int(a.size)
    cv = StratifiedKFold(5, shuffle=True, random_state=SEED)
    for tr, te in cv.split(X, y):
        train, test = X[tr], X[te]
        nc = NearestCentroid(metric="euclidean", priors="uniform", shrink_threshold=None)
        nc.fit(train, y[tr])
        pred = nc.classes_[nearest_point(test, nc.centroids_)]
        score("NearestCentroid", pred, nc.predict(test))
        km = KMeans(n_clusters=3, n_init=5, random_state=SEED, algorithm="lloyd").fit(train)
        score("KMeans", nearest_point(test, km.cluster_centers_), km.predict(test))
        mask = (np.arange(len(te)), te % X.shape[1])
        missing = test.copy()
        missing[mask] = np.nan
        ours = impute_one(train, missing)
        baseline = KNNImputer(n_neighbors=1).fit(train).transform(missing)
        score("KNNImputer", ours[mask], baseline[mask])
        bins = KBinsDiscretizer(n_bins=2, strategy="uniform", encode="ordinal", subsample=None)
        coded = uniform_two(code[tr], code[te])
        score("KBinsDiscretizer_grid", coded, bins.fit(code[tr]).transform(code[te]))
        score("KBinsDiscretizer_float", coded, bins.fit(train).transform(test))
    return {"shape": list(X.shape), "scale_for_bins": scale, "results": res}

def tests():
    vals = list(run(["imp,8,5,15,100,200", "bin,8,0,10", "bin,10,0,10",
                     "min,9,4,2,2,3", "min,18446744073709551615,0"]))
    assert vals == [100,0,1,2,1]
    ref = KBinsDiscretizer(n_bins=2, strategy="uniform", encode="ordinal").fit([[0],[20]])
    assert ref.transform([[8],[10]])[:,0].tolist() == vals[1:3]
    assert KNNImputer(n_neighbors=1).fit([[5,100],[15,200]]).transform([[8,np.nan]])[0,1] == vals[0]
    mx = np.finfo(float).max
    assert list(first_min([[1.,-0.,0.], [mx, mx, mx], [1e-300,0.,1.]])) == [1,0,1]
    assert list(first_min([[42.0]])) == [0]
    many = np.full((2, 5000), 2.)
    many[0, 2047] = many[0, 2048] = many[1, 4999] = 0
    assert first_min(many).tolist() == [2047,4999]
    for bad in [np.nan, np.inf, -1.]:
        try:
            first_min([[bad]])
        except ValueError:
            continue
        raise AssertionError("invalid distance accepted")
    return vals

if __name__ == "__main__":
    print(json.dumps({"python": sys.version.split()[0], "sklearn":sklearn.__version__,
                      "numpy":np.__version__,"folds":5, "seed":SEED, "smoke":tests(),
                      "iris":check(load_iris,10), "wine":check(load_wine,1000000)}, indent=2))
