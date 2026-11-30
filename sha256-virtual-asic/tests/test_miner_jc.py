"""pytest wrapper for EXP-JC1/JC1b (sha256d_miner_jc, HKFIX 0 and 1, vs golden and vs sha256d_miner, RPS 1..4).
Label: SIM.

Skipped when Verilator is not installed (the CI `python` job); the CI `rtl` job runs
run_miner_jc_tests.py directly, like run_miner_tests.py.
"""

import os
import shutil
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))


@pytest.mark.skipif(shutil.which("verilator") is None, reason="verilator not installed")
def test_miner_jc_all_rps():
    p = subprocess.run([sys.executable, os.path.join(HERE, "run_miner_jc_tests.py"), "--rps", "1,2,3,4",
                        "--hkfix", "0,1"],
                       capture_output=True, text=True, timeout=900)
    print(p.stdout)
    assert p.returncode == 0, p.stdout + p.stderr
