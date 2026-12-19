import pandas as pd
import numpy as np

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

ACCOUNT_MAPPING = {
    "ifrs-full_Assets": "assets",
    "ifrs-full_Liabilities": "liabilities",
    "ifrs-full_Equity": "equity",
    "ifrs-full_CurrentAssets": "current_assets",
    "ifrs-full_CurrentLiabilities": "current_liabilities",
    "ifrs-full_Revenue": "revenue",
    "dart_OperatingIncomeLoss": "operating_profit",
    "ifrs-full_ProfitLoss": "net_income",
    "ifrs-full_CashFlowsFromUsedInOperatingActivities": "operating_cash_flow",
}


def preprocess_financial_data(df):

    df = df.copy()

    # 금액 데이터 숫자형 변환
    amount_columns = ["thstrm_amount", "frmtrm_amount"]

    for col in amount_columns:
        df[col] = df[col].astype("string")
        df[col] = df[col].str.replace(",", "", regex=False)
        df[col] = df[col].str.strip()
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # 계정과목 표준화
    df["standard_account"] = df["account_id"].map(ACCOUNT_MAPPING)

    # 필요한 계정과목 추출
    df = df[
        df["standard_account"].notna() & df["sj_div"].isin(["BS", "IS", "CIS", "CF"])
    ].copy()

    return df


def convert_to_record(df, corp_name, year):

    record = {"corp_name": corp_name, "year": year}

    currencies = df["currency"].dropna().unique()

    if len(currencies) != 1:
        raise ValueError("통화 정보 확인 필요")

    record["currency"] = currencies[0]

    for account in ACCOUNT_MAPPING.values():

        result = df.loc[
            df["standard_account"] == account, ["thstrm_amount", "frmtrm_amount"]
        ].drop_duplicates()

        if len(result) == 1:

            record[account] = result["thstrm_amount"].iloc[0]

            record[f"prev_{account}"] = result["frmtrm_amount"].iloc[0]

        else:

            record[account] = np.nan
            record[f"prev_{account}"] = np.nan

            print(f"계정 확인 필요: {corp_name}, {year}, {account}")

    return record


def create_financial_dataset():

    companies = [
        "삼성전자",
        "SK하이닉스",
        "현대자동차",
        "기아",
        "LG전자",
        "삼성전기",
        "삼성SDI",
        "LG화학",
        "현대모비스",
        "LG생활건강",
    ]

    years = range(2021, 2026)

    records = []

    for corp_name in companies:
        for year in years:

            file_path = RAW_DIR / f"{corp_name}_{year}.csv"

            if not file_path.exists():
                print(f"파일 없음: {file_path.name}")
                continue

            df = pd.read_csv(file_path, dtype=str)

            processed_df = preprocess_financial_data(df)

            try:
                record = convert_to_record(processed_df, corp_name, year)

            except ValueError as e:
                print(f"처리 실패: {corp_name}, {year}, {e}")
                continue

            records.append(record)

            print(f"전처리 완료: {corp_name} {year}")

    return pd.DataFrame(records)


if __name__ == "__main__":

    dataset = create_financial_dataset()

    if dataset.empty:
        raise ValueError("전처리된 데이터가 없습니다.")

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    output_path = PROCESSED_DIR / "financial_dataset.csv"

    dataset.to_csv(output_path, index=False, encoding="utf-8-sig")

    print("\n===== 전처리 결과 =====")
    print(dataset.head())
    print("데이터 크기:", dataset.shape)
    print("결측치 개수:")
    print(dataset.isnull().sum())
    print(f"저장 완료: {output_path}")
