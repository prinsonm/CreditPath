from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_lists_four_personas() -> None:
    ids = [p["id"] for p in client.get("/api/v1/personas").json()]
    assert ids == ["rahul", "priya", "amit", "sneha"]


def test_score_endpoint_returns_five_factors_and_estimate_flag() -> None:
    body = client.get("/api/v1/personas/rahul/score").json()

    assert body["is_estimate"] is True
    assert len(body["factors"]) == 5
    assert 300 <= body["score"] <= 900


def test_unknown_persona_is_404_with_error_shape() -> None:
    response = client.get("/api/v1/personas/nobody/score")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "persona_not_found"


def test_simulation_pay_down_raises_score() -> None:
    response = client.post(
        "/api/v1/personas/rahul/simulations",
        json={
            "changes": [
                {"type": "pay_down_card", "account_id": "rahul-hdfc-cc", "amount_paise": 8_000_000}
            ]
        },
    )

    assert response.status_code == 200
    assert response.json()["delta"] > 0


def test_simulation_with_unknown_account_is_422() -> None:
    response = client.post(
        "/api/v1/personas/rahul/simulations",
        json={"changes": [{"type": "miss_payment", "account_id": "nope"}]},
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "invalid_simulation"


def test_action_plan_and_loan_savings() -> None:
    plan = client.get("/api/v1/personas/rahul/action-plan").json()
    savings = client.post(
        "/api/v1/personas/rahul/loan-savings",
        json={"loan_type": "personal_loan", "principal_paise": 50_000_000, "tenure_months": 36},
    ).json()

    assert plan["actions"]
    assert savings["rates_are_indicative"] is True
    assert savings["interest_saved_paise"] >= 0
