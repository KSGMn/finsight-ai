import time
import requests

from src.financial_service import get_financial_data_by_name
from src.dart_api import save_financial_data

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

success_count = 0
fail_count = 0
failed_list = []

for corp_name in companies:
    for year in years:

        try:
            df = get_financial_data_by_name(corp_name, year)

            save_financial_data(df, f"{corp_name}_{year}.csv")

            success_count += 1

            print(f"[성공] {corp_name} {year}년")

        except (ValueError, requests.RequestException) as e:
            fail_count += 1

            failed_list.append(
                {"corp_name": corp_name, "year": year, "error": type(e).__name__}
            )

            print(f"[실패] {corp_name} {year}년")

        finally:
            time.sleep(0.5)

print("\n===== 데이터 수집 결과 =====")
print(f"성공: {success_count}건")
print(f"실패: {fail_count}건")
print(f"실패 목록: {failed_list}")
