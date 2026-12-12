from backend.risk import evaluate
def test_empty_context_is_low_confidence_and_not_a_verdict():
    r=evaluate({"amount":100,"data_quality":"fair"})
    assert r.score == 0 and r.band == "LOW" and r.confidence == "LOW"
    assert "not proof" in r.interpretation
def test_multiple_independent_signals_raise_score_with_reasons():
    r=evaluate({"amount":10000,"customer_baseline_amount":500,"is_new_device":True,"geo_distance_km":1200,"transactions_10m":9,"failed_auth_24h":7,"new_beneficiary":True,"unusual_hour":True,"data_quality":"good"})
    assert r.score == 98 and r.band == "VERY_HIGH" and len(r.reasons) >= 6
def test_missing_data_is_exposed():
    r=evaluate({"amount":200,"customer_baseline_amount":100,"data_quality":"good"})
    assert "geo_distance_km" in r.missing_context
