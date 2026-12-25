"""Boundary examples and a tie policy that differs from uniform binning."""
import json
import numpy as np
from sklearn.preprocessing import KBinsDiscretizer
from nearest import run, uniform_two

def number_check():
    bins = KBinsDiscretizer(n_bins=2, strategy="uniform", encode="ordinal", subsample=None)
    xs = [8, 10, 12]
    ref = bins.fit([[0], [20]]).transform(np.array(xs)[:,None])[:,0].astype(int).tolist()
    direct = list(run(f"bin,{x},0,10" for x in xs))
    direct_imp = list(run(f"imp,{x},5,15,100,200" for x in xs))
    assert direct == ref == [0,1,1]
    assert direct_imp == [100,100,200]
    f = bins.fit([[.1],[.5]])
    edge = float(f.bin_edges_[0][1])
    fb = int(f.transform([[.3]])[0,0])
    exact = int(uniform_two([[1],[5]], [[3]])[0,0])
    return {"integer_input":xs,"impute":direct_imp, "rattle_bin":direct,
            "sklearn_bin":ref, "decimal_example":{"range":[.1,.5],"query":.3,
            "float64_edge":edge,"sklearn_float64":fb,"rattle_tenths":exact}}

if __name__=='__main__':
    print(json.dumps(number_check(),indent=2))
