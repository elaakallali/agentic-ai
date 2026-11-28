from app.evaluation import CASES, run_evaluation


def test_jury_evaluation_passes_all_offline_scenarios() -> None:
    report = run_evaluation()

    assert len(CASES) == 9  # Eight languages; Tunisian has two writing variants.
    assert report["summary"]["scenarios_passed"] == 9
    assert report["summary"]["success_rate_percent"] == 100.0
    assert report["summary"]["offline"] is True
    assert all(report["safety"].values())
