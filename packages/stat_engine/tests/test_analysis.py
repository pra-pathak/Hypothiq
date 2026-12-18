import pytest
from scipy.stats import ttest_ind
from stat_engine.frequentist import analyze, binary, decision, welch
from statsmodels.stats.proportion import confint_proportions_2indep, proportions_ztest


def test_reference():
    r = binary(500, 5000, 600, 5000)
    assert r["delta"] == pytest.approx(0.02)
    assert r["relative"] == pytest.approx(0.2)
    assert r["p"] == pytest.approx(proportions_ztest([600, 500], [5000, 5000])[1], abs=1e-10)
    assert [r["lower"], r["upper"]] == pytest.approx(
        confint_proportions_2indep(600, 5000, 500, 5000, method="newcomb"), abs=1e-10
    )
    swapped = binary(600, 5000, 500, 5000)
    assert swapped["p"] == r["p"] and swapped["delta"] == -r["delta"]
    assert decision(r, "PASS", 0.01, True) == "SMALL_EFFECT"
    assert decision(r, "PASS", 0, True) == "CONSIDER_PHASED_ROLLOUT"
    assert decision(r, "PASS", 0, False) == "DO_NOT_ROLLOUT"
    assert decision(r, "HARM", 0, False) == "STOP"
    assert decision(r, "UNCERTAIN", 0, True) == "HOLD_FOR_GUARDRAILS"


def test_sparse():
    assert binary(0, 5, 1, 6)["relative"] is None
    assert "Fisher" in binary(0, 5, 1, 6)["method"]
    for x in (0, 10):
        r = binary(x, 10, x, 10)
        assert r["p"] is None and r["lower"] < 0 < r["upper"]
    with pytest.raises(ValueError):
        binary(0, 0, 1, 2)


def test_welch():
    a, b = [0, 1, 4, 11], [2, 4, 6, 10, 31]
    ref = ttest_ind(b, a, equal_var=False)
    r = welch(a, b)
    assert r["p"] == pytest.approx(ref.pvalue, abs=1e-10)
    assert r["lower"] == pytest.approx(ref.confidence_interval().low, abs=1e-10)
    with pytest.raises(ValueError):
        welch([1, 1], [2, 2])


@pytest.mark.parametrize("gate", ["WAIT", "INVESTIGATE", "HOLD_FOR_GUARDRAILS"])
def test_abstention(gate):
    assert "primary" not in analyze({}, {"summary": {"gate": gate}})
