"""训练随机森林溶解度模型。"""

import argparse
import logging
from pathlib import Path

import pandas as pd

from aidd.features import SCHEME_CHOICES, build_matrix
from aidd.model import evaluate, save_model, train_model

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

def main() -> None:
    parser = argparse.ArgumentParser(description="训练 ESOL 溶解度模型")
    parser.add_argument("--train", default="data/esol_train.csv")
    parser.add_argument("--test", default="data/esol_test.csv")
    parser.add_argument("--features", default="both", choices=SCHEME_CHOICES,
                        help="特征方案：fp=仅指纹，desc=仅描述符，both=拼接")
    parser.add_argument("--model", default=None)
    parser.add_argument("--metrics", default=None)
    parser.add_argument("--n-estimators", type=int, default=100)
    args = parser.parse_args()

    # 默认输出路径带上方案名，避免三种方案互相覆盖
    args.model = args.model or f"models/rf_{args.features}.joblib"
    args.metrics = args.metrics or f"data/metrics_{args.features}.csv"

    train_df = pd.read_csv(args.train)
    test_df = pd.read_csv(args.test)
    X_train, y_train = build_matrix(train_df, args.features)
    X_test, y_test = build_matrix(test_df, args.features)

    logger.info("features=%s | train X=%s, test X=%s",
                args.features, X_train.shape, X_test.shape)

    model = train_model(X_train, y_train, n_estimators=args.n_estimators)

    train_metrics = evaluate(model, X_train, y_train)
    test_metrics = evaluate(model, X_test, y_test)

    logger.info("train | RMSE=%.4f MAE=%.4f R2=%.4f",
                train_metrics["rmse"], train_metrics["mae"], train_metrics["r2"])
    logger.info("test  | RMSE=%.4f MAE=%.4f R2=%.4f",
                test_metrics["rmse"], test_metrics["mae"], test_metrics["r2"])

    Path(args.model).parent.mkdir(parents=True, exist_ok=True)
    save_model(model, args.model)

    metrics_df = pd.DataFrame([
        {"split": "train", "features": args.features, **train_metrics},
        {"split": "test",  "features": args.features, **test_metrics},
    ])
    Path(args.metrics).parent.mkdir(parents=True, exist_ok=True)
    metrics_df.to_csv(args.metrics, index=False)
    logger.info("模型已保存: %s", args.model)
    logger.info("指标已保存: %s", args.metrics)

if __name__ == "__main__":
    main()
