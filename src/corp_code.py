import os
import requests
import pandas as pd
import zipfile
import io
import xml.etree.ElementTree as ET

from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("DART_API_KEY")

URL = "https://opendart.fss.or.kr/api/corpCode.xml"


def download_corp_codes():

    if not API_KEY:
        raise ValueError("API 인증키가 없습니다.")

    params = {"crtfc_key": API_KEY}

    response = requests.get(URL, params=params, timeout=60)

    response.raise_for_status()

    zip_buffer = io.BytesIO(response.content)

    if not zipfile.is_zipfile(zip_buffer):
        raise ValueError("DART 기업 정보 다운로드 실패")

    with zipfile.ZipFile(zip_buffer) as zip_file:
        xml_data = zip_file.read("CORPCODE.xml")

    return xml_data


def parse_corp_codes(xml_data):

    root = ET.fromstring(xml_data)

    records = []

    for item in root.findall("list"):

        records.append(
            {
                "corp_code": item.findtext("corp_code"),
                "corp_name": item.findtext("corp_name"),
                "stock_code": item.findtext("stock_code"),
                "modify_date": item.findtext("modify_date"),
            }
        )

    df = pd.DataFrame(records)

    return df


def save_corp_codes(df):

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    file_path = RAW_DIR / "corp_codes.csv"

    df.to_csv(file_path, index=False, encoding="utf-8-sig")

    return file_path


def get_corp_code(corp_name):

    file_path = RAW_DIR / "corp_codes.csv"

    df = pd.read_csv(file_path, dtype=str, keep_default_na=False)

    result = df.loc[
        (df["corp_name"] == corp_name) & (df["stock_code"].str.strip() != ""),
        "corp_code",
    ]

    if result.empty:
        raise ValueError(f"상장기업을 찾을 수 없습니다: {corp_name}")

    if len(result) > 1:
        raise ValueError(f"동일한 기업명이 존재합니다: {corp_name}")

    return result.iloc[0]


if __name__ == "__main__":

    xml_data = download_corp_codes()

    df = parse_corp_codes(xml_data)

    print(df.head())
    print("전체 기업 수:", len(df))

    file_path = save_corp_codes(df)

    print(f"저장 완료: {file_path}")

    print("삼성전자:", get_corp_code("삼성전자"))
    print("SK하이닉스:", get_corp_code("SK하이닉스"))
