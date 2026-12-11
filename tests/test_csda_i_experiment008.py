"""Design-contract tests for the CSDA Part I 100-point experiment."""
from __future__ import annotations
import importlib.util
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"paper"/"csda-numerical-methods-for-cv-I"/"experiments"/"experiment008"/"run.py"
SPEC=importlib.util.spec_from_file_location("csda_i_experiment008_test",SCRIPT)
MODULE=importlib.util.module_from_spec(SPEC)
assert SPEC is not None and SPEC.loader is not None
SPEC.loader.exec_module(MODULE)

def test_grid_has_100_candidates_and_same_endpoints_as_1000():
    for n in (64,128,256,512,1024,2048):
        a=MODULE.candidate_grid(n,100);b=MODULE.candidate_grid(n,1000)
        assert len(a)==100 and a[0]==b[0] and a[-1]==b[-1]
        assert np.all(np.diff(np.log(a))>0)

def test_optimizer_matrix_contains_all_methods_and_coordinates():
    actual={(method,space) for _,method,space in MODULE.OPTIMIZER_CASES}
    expected={(m,s) for m in ("grid","brentq","newton","secant","bisect","lbfgsb")
              for s in ("lambda","smoothness")}
    assert actual==expected and len(MODULE.OPTIMIZER_CASES)==12
