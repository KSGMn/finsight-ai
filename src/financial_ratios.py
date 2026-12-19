import pandas as pd
import numpy as np

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DIR = BASE_DIR / "data" / "processed"


def safe_divide(numerator, denominator):

    valid_denominator = denominator.where(denominator > 0, np.nan)

    return numerator / valid_denominator


def calculate_financial_ratios(df):

    df = df.copy()

    # 평균 자산 및 자본
    avg_assets = (df["assets"] + df["prev_assets"]) / 2

    avg_equity = (df["equity"] + df["prev_equity"]) / 2

    # 1. 안정성 지표
    df["debt_ratio"] = safe_divide(df["liabilities"], df["equity"]) * 100

    df["current_ratio"] = (
        safe_divide(df["current_assets"], df["current_liabilities"]) * 100
    )

    # 2. 수익성 지표
    df["operating_margin"] = safe_divide(df["operating_profit"], df["revenue"]) * 100

    df["net_margin"] = safe_divide(df["net_income"], df["revenue"]) * 100

    df["roe"] = safe_divide(df["net_income"], avg_equity) * 100

    df["roa"] = safe_divide(df["net_income"], avg_assets) * 100

    # 3. 성장성 지표
    df["revenue_growth"] = (
        safe_divide(df["revenue"] - df["prev_revenue"], df["prev_revenue"]) * 100
    )

    # 4. 활동성 지표
    df["asset_turnover"] = safe_divide(df["revenue"], avg_assets)

    # 5. 현금흐름 지표
    df["cash_flow_margin"] = safe_divide(df["operating_cash_flow"], df["revenue"]) * 100

    return df


if __name__ == "__main__":

    file_path = PROCESSED_DIR / "financial_dataset.csv"

    df = pd.read_csv(file_path, dtype={"corp_name": str, "currency": str})

    result_df = calculate_financial_ratios(df)

    columns = [
        "corp_name",
        "year",
        "debt_ratio",
        "current_ratio",
        "operating_margin",
        "net_margin",
        "roe",
        "roa",
        "revenue_growth",
        "asset_turnover",
        "cash_flow_margin",
    ]

    print(result_df[columns].round(2))

    print("\n결측치 개수")
    print(result_df[columns].isnull().sum())

    output_path = PROCESSED_DIR / "financial_features.csv"

    result_df.to_csv(output_path, index=False, encoding="utf-8-sig")

    print(f"저장 완료: {output_path}")
