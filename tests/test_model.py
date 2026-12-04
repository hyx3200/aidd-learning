import numpy as np
import pytest

from aidd.model import evaluate, load_model, save_model, train_model


def _toy_data():
    """40 行 64 维的玩具数据，标签是前两列的组合。"""
    rng = np.random.default_rng(0)
    X = rng.integers(0, 2, size=(40, 64), dtype=np.int8)
    y = X[:, 0] * 1.0 + X[:, 1] * 0.5
    return X, y


def test_train_and_evaluate_returns_metrics():
    X, y = _toy_data()
    model = train_model(X, y, n_estimators=50, random_state=42)

    res = evaluate(model, X, y)

    for key in ("rmse", "mae", "r2"):
        assert key in res, f"evaluate 应返回键 {key!r}，实际 keys={list(res)}"
        assert isinstance(res[key], float), f"{key} 应为 float，实际 {type(res[key])}"

    assert res["rmse"] < 0.5
    assert res["mae"]  < 0.5
    assert res["r2"]   > 0.8


def test_save_load_roundtrip(tmp_path):
    X, y = _toy_data()
    model = train_model(X, y, n_estimators=20, random_state=42)

    path = tmp_path / "rf.joblib"
    save_model(model, str(path))
    assert path.exists()

    model2 = load_model(str(path))
    np.testing.assert_allclose(
        model.predict(X), model2.predict(X), rtol=1e-9, atol=1e-9
    )
    assert model2.n_estimators == model.n_estimators


def test_evaluate_perfect_prediction():
    X, y = _toy_data()

    class _PerfectModel:
        def predict(self, X_):
            return y.copy()

    res = evaluate(_PerfectModel(), X, y)

    assert res["rmse"] == pytest.approx(0.0, abs=1e-12)
    assert res["mae"]  == pytest.approx(0.0, abs=1e-12)
    assert res["r2"]   == pytest.approx(1.0, rel=1e-9)