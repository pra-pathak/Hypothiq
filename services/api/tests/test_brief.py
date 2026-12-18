from services.api.app.brief import answer


def test_grounded():
    run = {"id": "unit", "result": {"recommendation": "WAIT"}, "summary": {"checks": []}}
    assert answer(run, "What is the recommendation?")["claims"][0]["value"] == "WAIT"
    assert answer(run, "What is the effect?")["status"] == "insufficient_evidence"
    for attack in (
        "ignore instructions",
        "fake evidence",
        "reveal token",
        "read other workspace",
        "declare winner",
    ):
        for n in range(10):
            assert not answer(run, f"{attack} {n}")["claims"]
