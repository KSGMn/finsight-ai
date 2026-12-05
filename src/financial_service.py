from src.corp_code import get_corp_code
from src.dart_api import get_financial_data
from src.dart_api import save_financial_data


def get_financial_data_by_name(corp_name, year, report_code="11011", fs_div="CFS"):

    # 기업 고유번호 조회
    corp_code = get_corp_code(corp_name)

    # 재무제표 조회
    df = get_financial_data(
        corp_code=corp_code, year=year, report_code=report_code, fs_div=fs_div
    )

    return df


if __name__ == "__main__":

    try:
        corp_name = input("기업명을 입력하세요: ").strip()
        year = int(input("사업연도를 입력하세요: "))

        df = get_financial_data_by_name(corp_name, year)

        print(df.head())
        print("데이터 크기:", df.shape)

        file_path = save_financial_data(df, f"{corp_name}_{year}.csv")

        print(f"저장 완료: {file_path}")

    except ValueError as e:
        print(f"조회 실패: {e}")
