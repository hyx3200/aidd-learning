import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import root_mean_squared_error, mean_absolute_error, r2_score
import matplotlib
matplotlib.use("Agg")          # 无界面后端，必须在 pyplot 之前
import matplotlib.pyplot as plt
from w4_day2 import build_xy

def evaluate(model, X, y) -> dict:
    """返回 RMSE / MAE / R2。"""
    pred = model.predict(X)
    return {
        "RMSE": root_mean_squared_error(y, pred),
        "MAE": mean_absolute_error(y, pred),
        "R2": r2_score(y, pred),
    }
def plot_pred_vs_true(y_true, y_pred, path: str = "data/pred_vs_true.png") -> None:
    """真实值 vs 预测值散点，附 y=x 参考线。"""
    lo = min(y_true.min(), y_pred.min()) - 0.5
    hi = max(y_true.max(), y_pred.max()) + 0.5

    fig, ax = plt.subplots(figsize=(6, 6))
    ax.scatter(y_true, y_pred, s=10, alpha=0.6)
    ax.plot([lo, hi], [lo, hi], "r--", lw=1)
    ax.set_xlabel("True logS")
    ax.set_ylabel("Predicted logS")
    ax.set_title("Random Forest: test set")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)

if __name__ == "__main__":
    train = pd.read_csv("data/esol_train.csv")
    test = pd.read_csv("data/esol_test.csv")
    X_train, y_train = build_xy(train)
    X_test, y_test = build_xy(test)

    model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    model.fit(X_train, y_train)

    print("训练集:", evaluate(model, X_train, y_train))
    print("测试集:", evaluate(model, X_test, y_test))
    
    pred_test = model.predict(X_test)
    plot_pred_vs_true(y_test, pred_test)
    print("图已保存: data/pred_vs_true.png")

