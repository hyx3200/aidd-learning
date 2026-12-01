import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import root_mean_squared_error, mean_absolute_error, r2_score
from w4_day2 import build_xy

def evaluate(model, X, y) -> dict:
    """返回 RMSE / MAE / R2。"""
    pred = model.predict(X)
    return {
        "RMSE": root_mean_squared_error(y, pred),
        "MAE": mean_absolute_error(y, pred),
        "R2": r2_score(y, pred),
    }

if __name__ == "__main__":
    train = pd.read_csv("data/esol_train.csv")
    test = pd.read_csv("data/esol_test.csv")
    X_train, y_train = build_xy(train)
    X_test, y_test = build_xy(test)

    model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)

    print("训练集:", evaluate(model, X_train, y_train))
    print("测试集:", evaluate(model, X_test, y_test))