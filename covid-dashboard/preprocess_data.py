import pandas as pd
import numpy as np

# 데이터 로드
print("Loading data...")
df = pd.read_csv("WHO-COVID-19-global-data.csv")

print("=" * 60)
print("COVID-19 Data Preprocessing")
print("=" * 60)

# ============================================
# 1. 날짜 형식 변환
# ============================================
print("\n[1] 날짜 형식 변환")
print(f"Before: {df['Date_reported'].dtype}")

# 문자열을 datetime 형식으로 변환
df["Date_reported"] = pd.to_datetime(df["Date_reported"])

print(f"After: {df['Date_reported'].dtype}")
print(f"Sample: {df['Date_reported'].iloc[0]}")

# 날짜에서 연도, 월, 주차 추출 (나중에 필터링/그룹화에 유용)
df["Year"] = df["Date_reported"].dt.year
df["Month"] = df["Date_reported"].dt.month
df["Week"] = df["Date_reported"].dt.isocalendar().week

print(f"Added columns: Year, Month, Week")

# ============================================
# 2. 결측치(NaN) 처리
# ============================================
print("\n[2] 결측치 확인 및 처리")

# 결측치 개수 확인
print("\nMissing values before:")
print(df.isnull().sum())

# New_cases, New_deaths의 NaN을 0으로 채우기
# (보고가 없었다 = 0건으로 해석)
df["New_cases"] = df["New_cases"].fillna(0)
df["New_deaths"] = df["New_deaths"].fillna(0)

# Cumulative 컬럼은 이전 값으로 채우기 (forward fill)
df["Cumulative_cases"] = df.groupby("Country")["Cumulative_cases"].fillna(
    method="ffill"
)
df["Cumulative_deaths"] = df.groupby("Country")["Cumulative_deaths"].fillna(
    method="ffill"
)

# 그래도 남은 NaN은 0으로 (데이터 시작 시점)
df["Cumulative_cases"] = df["Cumulative_cases"].fillna(0)
df["Cumulative_deaths"] = df["Cumulative_deaths"].fillna(0)

print("\nMissing values after:")
print(df.isnull().sum())

# ============================================
# 3. 데이터 타입 변환
# ============================================
print("\n[3] 데이터 타입 변환")

# 정수형으로 변환 (소수점 불필요)
df["New_cases"] = df["New_cases"].astype(int)
df["New_deaths"] = df["New_deaths"].astype(int)
df["Cumulative_cases"] = df["Cumulative_cases"].astype(int)
df["Cumulative_deaths"] = df["Cumulative_deaths"].astype(int)

print("Converted to int: New_cases, New_deaths, Cumulative_cases, Cumulative_deaths")

# ============================================
# 4. 데이터 정렬
# ============================================
print("\n[4] 데이터 정렬")

# 국가별, 날짜순 정렬
df = df.sort_values(["Country", "Date_reported"]).reset_index(drop=True)
print("Sorted by: Country, Date_reported")

# ============================================
# 5. 이상치 확인
# ============================================
print("\n[5] 이상치 확인")

# 음수 값 확인 (있으면 안 됨)
negative_cases = (df["New_cases"] < 0).sum()
negative_deaths = (df["New_deaths"] < 0).sum()

print(f"Negative new_cases: {negative_cases}")
print(f"Negative new_deaths: {negative_deaths}")

# 음수를 0으로 처리
df.loc[df["New_cases"] < 0, "New_cases"] = 0
df.loc[df["New_deaths"] < 0, "New_deaths"] = 0

# ============================================
# 6. 전처리된 데이터 저장
# ============================================
print("\n[6] 전처리된 데이터 저장")

# data_processed 폴더에 저장
output_path = "data_processed/covid_cleaned.csv"
df.to_csv(output_path, index=False)

print(f"Saved to: {output_path}")
print(f"Total rows: {len(df):,}")
print(f"Total columns: {len(df.columns)}")

# ============================================
# 7. 전처리 후 요약 통계
# ============================================
print("\n[7] 전처리 후 데이터 요약")
print("\nColumns:", df.columns.tolist())
print("\nData types:")
print(df.dtypes)

print("\n=== Sample (Latest 5 rows) ===")
print(df.tail())

print("\n" + "=" * 60)
print("Preprocessing completed!")
print("=" * 60)
