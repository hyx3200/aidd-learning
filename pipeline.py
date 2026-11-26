import argparse
import logging
from pathlib import Path

import pandas as pd

from aidd.data_utils import load_csv, save_csv, clean_smiles, dedup, quality_report

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(description="Chembl 数据清洗流水线")
    parser.add_argument("--input", default="chembl_dataset.csv")
    parser.add_argument("--out", default="data/clean.csv")
    parser.add_argument("--count", type=int, default=500)
    args = parser.parse_args()

    # 确保输出目录存在（放在保存之前）
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path("data").mkdir(parents=True, exist_ok=True)

    df = load_csv(args.input).head(args.count)
    logger.info("读入 %d 行（截取前 %d 行）", len(df), args.count)

    before = len(df)
    df = clean_smiles(df)
    logger.info("clean_smiles: %d -> %d 行", before, len(df))

    before = len(df)
    df = dedup(df)
    logger.info("dedup: %d -> %d 行", before, len(df))

    save_csv(df, args.out)
    logger.info("清洗结果已保存到 %s", args.out)

    report = quality_report(df)
    report_df = pd.DataFrame({
        "metric": list(report.keys()),
        "value": list(report.values())
    })
    report_path = Path("data/quality_report.csv")
    report_df.to_csv(report_path, index=False, encoding="utf-8")
    logger.info("质量报告已保存到 %s", report_path)


if __name__ == "__main__":
    main()