"""The leak receipt must use the reference pressure it reports."""
import json
import math
import subprocess
import sys
from pathlib import Path

import pytest

from src.calc_leak_rate import dimensional_proof, leak_rate_to_mass_flow_g_year

ROOT = Path(__file__).resolve().parents[1]


def receipt(pressure, reference):
    out = subprocess.run(
        [sys.executable, "scripts/triage_leak_receipt.py", "--leak", "1e-7", "--temperature-k", "293.15",
         "--pressure-bar-abs", str(pressure), "--reference-pressure-bar", str(reference)],
        cwd=ROOT, env={"PYTHONPATH": str(ROOT)}, check=True, capture_output=True, text=True).stdout
    return json.loads(out)


@pytest.mark.parametrize("pressure", [1.0, 5.0, 15.0])
def test_reference_conversion_has_unit_pressure_ratio(pressure):
    r = receipt(pressure, pressure)
    assert r["interpretation"] == "REFERENCE_THROUGHPUT_CONVERSION"
    assert r["pressure_ratio"] == 1.0
    assert math.isclose(r["m_dot_g_year"], receipt(1.0, 1.0)["m_dot_g_year"], rel_tol=1e-12)


@pytest.mark.parametrize("pressure,reference", [(1.0, 1.0), (15.0, 1.0), (12.0, 5.0)])
def test_receipt_agrees_with_the_engine(pressure, reference):
    expected = leak_rate_to_mass_flow_g_year(1e-7, 293.15, pressure, reference)
    assert math.isclose(receipt(pressure, reference)["m_dot_g_year"], expected, rel_tol=1e-12)


def test_default_reference_pressure_is_unchanged():
    assert dimensional_proof(1e-7, 293.15, 15.0)["pressure_ratio"] == 15.0
