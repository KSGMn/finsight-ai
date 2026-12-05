import os
import requests
import pandas as pd

from pathlib import Path
from dotenv import load_dotenv

# 프로젝트 경로 설정
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

# 환경변수 불러오기
load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("DART_API_KEY")

URL = "https://opendart.fss.or.kr/api/fnlttSinglAcntAll.json"


# 재무제표 조회 함수
def get_financial_data(corp_code, year, report_code="11011", fs_div="CFS"):
    if not API_KEY:
        raise ValueError("API 인증키가 없습니다.")

    params = {
        "crtfc_key": API_KEY,
        "corp_code": corp_code,
        "bsns_year": str(year),
        "reprt_code": report_code,
        "fs_div": fs_div,
    }

    # API 요청
    response = requests.get(URL, params=params, timeout=30)

    # HTTP 오류 확인
    response.raise_for_status()

    # JSON 변환
    result = response.json()

    # DART API 오류 확인
    if result["status"] != "000":
        raise ValueError(f"DART API 오류: {result['status']} " f"{result['message']}")

    # DataFrame 변환
    df = pd.DataFrame(result["list"])

    return df


def save_financial_data(df, file_name):

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    file_path = RAW_DIR / file_name

    df.to_csv(file_path, index=False, encoding="utf-8-sig")

    return file_path


if __name__ == "__main__":

    years = [2023, 2024, 2025]

    for year in years:

        df = get_financial_data(corp_code="00126380", year=year)

        file_path = save_financial_data(df, f"samsung_{year}.csv")

        print(f"{year}년 데이터 저장 완료")
