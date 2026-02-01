import pandas as pd

# 데이터 로드
df = pd.read_csv("WHO-COVID-19-global-data.csv")

# 기본 정보 출력
print("Columns:", df.columns.tolist())
print("Total rows:", len(df))

# 날짜 범위 확인 (과거 데이터 포함 여부)
print("\nOldest date:", df["Date_reported"].min())
print("Latest date:", df["Date_reported"].max())

# 최신 데이터 샘플 (2025-2026년)
print("\n=== Latest 10 rows ===")
print(df.tail(10))

# 과거 데이터 샘플 (2020년 초반)
print("\n=== First 10 rows (2020) ===")
print(df.head(10))

# 국가 수 확인
print("\nTotal countries:", df["Country"].nunique())

# 2025년 이후 데이터 통계
recent = df[df["Date_reported"] >= "2025-01-01"]
print(f"\nData since 2025: {len(recent):,} rows")
print(f"Total new cases in 2025-2026: {recent['New_cases'].sum():,}")
print(f"Total new deaths in 2025-2026: {recent['New_deaths'].sum():,}")
