"""模型训练、评估与持久化。"""

import joblib
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error


def train_model(
    X: np.ndarray,
    y: np.ndarray,
    n_estimators: int = 100,
    random_state: int = 42,
) -> RandomForestRegressor:
    """训练随机森林回归模型。"""
    # TODO 4.2-1：构造 → fit → return
    model = RandomForestRegressor(
        n_estimators=n_estimators,
        random_state=random_state,
        n_jobs=-1,
    )
    model.fit(X, y)
    return model

def evaluate(model, X: np.ndarray, y: np.ndarray) -> dict:
    """返回 RMSE / MAE / R2。"""
    # TODO 4.2-2：predict → 三个指标（注意参数顺序 y_true, y_pred）
    y_pred = model.predict(X)
    rmse = root_mean_squared_error(y, y_pred)
    mae  = mean_absolute_error(y, y_pred)
    r2   = r2_score(y, y_pred)
    return {"rmse": float(rmse), "mae": float(mae), "r2": float(r2)}

def save_model(model, path: str) -> None:
    """保存模型到 .joblib。"""
    # TODO 4.2-3：joblib.dump，compress=3
    joblib.dump(model, path, compress=3)

def load_model(path: str):
    """从 .joblib 加载模型。"""
    return joblib.load(path)