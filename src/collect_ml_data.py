import time
import requests
import pandas as pd

from pathlib import Path
from src.dart_api import API_KEY, get_financial_data

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
ML_DIR = RAW_DIR / "ml"

ML_DIR.mkdir(parents=True, exist_ok=True)


def get_listed_companies():

    df = pd.read_csv(RAW_DIR / "corp_codes.csv", dtype=str, keep_default_na=False)

    df = df[df["stock_code"].str.strip() != ""].copy()

    return df


def get_company_info(corp_code):

    url = "https://opendart.fss.or.kr/api/company.json"

    params = {"crtfc_key": API_KEY, "corp_code": corp_code}

    response = requests.get(url, params=params, timeout=30)

    response.raise_for_status()

    result = response.json()

    if result["status"] == "013":
        return None

    if result["status"] != "000":
        raise ValueError(f"DART 오류: {result['status']}")

    return result


def select_companies(target_count=100):

    df = get_listed_companies()

    # 무작위 순서로 섞기
    df = df.sample(frac=1, random_state=42)

    records = []

    for _, row in df.iterrows():

        corp_code = row["corp_code"]

        try:
            info = get_company_info(corp_code)

        finally:
            time.sleep(0.5)

        if info is None:
            continue

        # 코스피, 코스닥 기업만 선택
        if info["corp_cls"] not in ["Y", "K"]:
            continue

        # 12월 결산기업만 선택
        if info.get("acc_mt") != "12":
            continue

        # 금융기업 제외
        industry = info.get("induty_code", "").strip()

        if not industry:
            continue

        if industry.startswith(("64", "65", "66")):
            continue

        records.append(
            {
                "corp_code": corp_code,
                "corp_name": info["corp_name"],
                "stock_code": info["stock_code"],
                "industry": industry,
            }
        )

        print(f"[{len(records)}/{target_count}] " f"{info['corp_name']}")

        if len(records) >= target_count:
            break

    return pd.DataFrame(records)


def collect_ml_data(companies):

    years = range(2021, 2026)

    success = 0
    failed = 0
    skipped = 0

    for _, row in companies.iterrows():

        corp_code = row["corp_code"]
        corp_name = row["corp_name"]

        for year in years:

            file_path = ML_DIR / f"{corp_code}_{year}.csv"

            # 이미 수집된 데이터는 건너뛰기
            if file_path.exists():
                skipped += 1
                continue

            try:

                df = get_financial_data(corp_code, year)

                df.to_csv(file_path, index=False, encoding="utf-8-sig")

                success += 1

                print(f"[성공] {corp_name} {year}")

            except ValueError as e:

                if "DART API 오류: 013" not in str(e):
                    raise

                failed += 1

                print(f"[데이터 없음] {corp_name} {year}")

            finally:
                time.sleep(0.5)

    print("\n===== 수집 결과 =====")
    print("성공:", success)
    print("실패:", failed)
    print("기존 파일:", skipped)


if __name__ == "__main__":

    try:
        companies = select_companies(target_count=100)

        companies.to_csv(ML_DIR / "ml_companies.csv", index=False, encoding="utf-8-sig")

        print("선정 기업 수:", len(companies))

        collect_ml_data(companies)

    except requests.RequestException as e:
        print("네트워크 오류:", type(e).__name__)
