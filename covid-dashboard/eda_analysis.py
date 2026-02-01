import pandas as pd
import numpy as np

# 전처리된 데이터 로드
print("Loading cleaned data...")
df = pd.read_csv('data_processed/covid_cleaned.csv')

# 날짜 컬럼을 다시 datetime으로 변환 (CSV 저장 후 문자열로 바뀜)
df['Date_reported'] = pd.to_datetime(df['Date_reported'])

print("=" * 60)
print("COVID-19 EDA (Exploratory Data Analysis)")
print("=" * 60)

# ============================================
# 1. 전체 데이터 기술 통계
# ============================================
print("\n[1] Overall Statistics")
print("-" * 60)

total_cases = df['Cumulative_cases'].max()
total_deaths = df['Cumulative_deaths'].max()

print(f"Total confirmed cases (worldwide): {total_cases:,}")
print(f"Total deaths (worldwide): {total_deaths:,}")
print(f"Global case fatality rate: {(total_deaths/total_cases*100):.2f}%")

print(f"\nDate range: {df['Date_reported'].min()} ~ {df['Date_reported'].max()}")
print(f"Total countries/regions: {df['Country'].nunique()}")
print(f"WHO regions: {df['WHO_region'].unique().tolist()}")

# ============================================
# 2. 국가별 누적 확진자 TOP 10
# ============================================
print("\n[2] Top 10 Countries by Total Cases")
print("-" * 60)

# 각 국가의 최신 누적 확진자 수
top_cases = df.groupby('Country')['Cumulative_cases'].max().sort_values(ascending=False).head(10)

print("\nRank | Country | Total Cases")
print("-" * 40)
for rank, (country, cases) in enumerate(top_cases.items(), 1):
    print(f"{rank:4d} | {country:30s} | {cases:>12,}")

# ============================================
# 3. 국가별 누적 사망자 TOP 10
# ============================================
print("\n[3] Top 10 Countries by Total Deaths")
print("-" * 60)

top_deaths = df.groupby('Country')['Cumulative_deaths'].max().sort_values(ascending=False).head(10)

print("\nRank | Country | Total Deaths")
print("-" * 40)
for rank, (country, deaths) in enumerate(top_deaths.items(), 1):
    print(f"{rank:4d} | {country:30s} | {deaths:>12,}")

# ============================================
# 4. 시기별 분석 (연도별)
# ============================================
print("\n[4] Yearly Analysis")
print("-" * 60)

yearly = df.groupby('Year').agg({
    'New_cases': 'sum',
    'New_deaths': 'sum'
}).reset_index()

print("\nYear | New Cases | New Deaths")
print("-" * 40)
for _, row in yearly.iterrows():
    print(f"{int(row['Year'])} | {int(row['New_cases']):>12,} | {int(row['New_deaths']):>10,}")

# ============================================
# 5. 피크 시기 분석 (주간 신규 확진자 최대)
# ============================================
print("\n[5] Peak Periods Analysis")
print("-" * 60)

# 전세계 주간 신규 확진자 합계
weekly_global = df.groupby('Date_reported')['New_cases'].sum().reset_index()
peak_week = weekly_global.loc[weekly_global['New_cases'].idxmax()]

print(f"\nPeak week (global new cases):")
print(f"  Date: {peak_week['Date_reported']}")
print(f"  New cases: {int(peak_week['New_cases']):,}")

# 전세계 주간 신규 사망자 합계
weekly_deaths = df.groupby('Date_reported')['New_deaths'].sum().reset_index()
peak_deaths_week = weekly_deaths.loc[weekly_deaths['New_deaths'].idxmax()]

print(f"\nPeak week (global new deaths):")
print(f"  Date: {peak_deaths_week['Date_reported']}")
print(f"  New deaths: {int(peak_deaths_week['New_deaths']):,}")

# ============================================
# 6. WHO 지역별 분석
# ============================================
print("\n[6] Analysis by WHO Region")
print("-" * 60)

region_stats = df.groupby('WHO_region').agg({
    'Cumulative_cases': 'max',
    'Cumulative_deaths': 'max'
}).reset_index()

region_stats = region_stats.sort_values('Cumulative_cases', ascending=False)

print("\nWHO Region | Total Cases | Total Deaths")
print("-" * 50)
for _, row in region_stats.iterrows():
    print(f"{row['WHO_region']:10s} | {int(row['Cumulative_cases']):>12,} | {int(row['Cumulative_deaths']):>12,}")

# ============================================
# 7. 한국 데이터 상세 분석
# ============================================
print("\n[7] South Korea (Republic of Korea) Analysis")
print("-" * 60)

# 한국 데이터 필터링 (국가 코드 KR 또는 국가명에 Korea 포함)
korea = df[df['Country_code'] == 'KR'].copy()

if len(korea) > 0:
    print(f"\nTotal cases: {korea['Cumulative_cases'].max():,}")
    print(f"Total deaths: {korea['Cumulative_deaths'].max():,}")
    print(f"Case fatality rate: {(korea['Cumulative_deaths'].max()/korea['Cumulative_cases'].max()*100):.2f}%")
    
    # 한국 피크 시기
    korea_peak = korea.loc[korea['New_cases'].idxmax()]
    print(f"\nPeak week:")
    print(f"  Date: {korea_peak['Date_reported']}")
    print(f"  New cases: {int(korea_peak['New_cases']):,}")
    
    # 최근 추세 (최근 4주)
    recent_korea = korea.tail(4)
    avg_recent_cases = recent_korea['New_cases'].mean()
    
    print(f"\nRecent trend (last 4 weeks):")
    print(f"  Average new cases per week: {int(avg_recent_cases):,}")
else:
    print("No data found for South Korea (KR)")

# ============================================
# 8. 최근 vs 과거 비교 (2025 vs 2021)
# ============================================
print("\n[8] Recent (2025) vs Peak Year (2021) Comparison")
print("-" * 60)

year_2021 = df[df['Year'] == 2021]['New_cases'].sum()
year_2025 = df[df['Year'] == 2025]['New_cases'].sum()

print(f"\n2021 total new cases: {int(year_2021):,}")
print(f"2025 total new cases: {int(year_2025):,}")
print(f"Reduction: {((year_2021 - year_2025) / year_2021 * 100):.1f}%")

# ============================================
# 9. 데이터 품질 체크
# ============================================
print("\n[9] Data Quality Check")
print("-" * 60)

# 보고하는 국가 수 추이
countries_2020 = df[df['Year'] == 2020]['Country'].nunique()
countries_2025 = df[df['Year'] == 2025]['Country'].nunique()

print(f"\nReporting countries in 2020: {countries_2020}")
print(f"Reporting countries in 2025: {countries_2025}")
print(f"Change: {countries_2025 - countries_2020} countries")

print("\n" + "=" * 60)
print("EDA Analysis Completed!")
print("=" * 60)

# ============================================
# 10. 결과 요약 파일 저장 (선택사항)
# ============================================
print("\n[10] Saving summary report...")

with open('data_processed/eda_summary.txt', 'w', encoding='utf-8') as f:
    f.write("COVID-19 EDA Summary Report\n")
    f.write("=" * 60 + "\n\n")
    f.write(f"Total Cases: {total_cases:,}\n")
    f.write(f"Total Deaths: {total_deaths:,}\n")
    f.write(f"\nTop 5 Countries by Cases:\n")
    for rank, (country, cases) in enumerate(top_cases.head(5).items(), 1):
        f.write(f"  {rank}. {country}: {cases:,}\n")

print("Summary saved to: data_processed/eda_summary.txt")
