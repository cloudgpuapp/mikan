import json

import pytest

from mikan.eval.cli import main
from mikan.eval.power import analytic_power, min_detectable_margin, required_n, simulated_power


@pytest.mark.parametrize("true_diff", [0.0, 0.02])
def test_power_json_matches_public_calculations(capsys, true_diff):
    n, disagreement, delta, confidence, target, sims, seed = 3080, 0.1, 0.02, 0.9, 0.85, 200, 17
    assert main(["power", "--n", str(n), "--disagreement", str(disagreement), "--delta", str(delta),
                 "--true-diff", str(true_diff), "--confidence", str(confidence),
                 "--target-power", str(target), "--sims", str(sims), "--seed", str(seed),
                 "--json"]) == 0
    result = json.loads(capsys.readouterr().out)
    expected = {
        "n": n, "disagreement": disagreement, "delta": delta, "true_diff": true_diff,
        "confidence": confidence, "target_power": target, "sims": sims, "seed": seed,
        "analytic_power": analytic_power(n, disagreement, delta, true_diff, confidence),
        "simulated_power": simulated_power(n, disagreement, delta, true_diff, confidence, sims, seed),
        "min_detectable_margin": min_detectable_margin(n, disagreement, target, confidence),
    }
    if delta > true_diff:
        expected["required_n"] = required_n(disagreement, delta, true_diff, target, confidence)
    assert result == expected


def test_power_still_defaults_to_text(capsys):
    assert main(["power", "--n", "3080", "--disagreement", "0.1", "--delta", "0.02"]) == 0
    text = capsys.readouterr().out
    assert text.startswith("n = 3080, disagreement = 0.1000, delta = 0.0200, true diff = 0.0000\n")
    assert "required n for 80% power:" in text
