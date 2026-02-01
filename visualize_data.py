import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import seaborn as sns

# 한글 폰트 설정 (Windows 기준)
plt.rcParams['font.family'] = 'Malgun Gothic'  # 맑은 고딕
plt.rcParams['axes.unicode_minus'] = False  # 마이너스 기호 깨짐 방지

# Seaborn 스타일 설정
sns.set_style("whitegrid")
sns.set_palette("husl")

# 데이터 로드
print("Loading data...")
df = pd.read_csv('data_processed/covid_cleaned.csv')
df['Date_reported'] = pd.to_datetime(df['Date_reported'])

print("=" * 60)
print("COVID-19 Data Visualization")
print("=" * 60)

# 시각화 저장 폴더 확인
import os
if not os.path.exists('visualizations'):
    os.makedirs('visualizations')
    print("\nCreated 'visualizations' folder")

# ============================================
# 1. 연도별 확진자/사망자 추이 (막대 그래프)
# ============================================
print("\n[1] Creating yearly trends chart...")

yearly = df.groupby('Year').agg({
    'New_cases': 'sum',
    'New_deaths': 'sum'
}).reset_index()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

# 확진자
ax1.bar(yearly['Year'], yearly['New_cases'], color='steelblue', alpha=0.8)
ax1.set_xlabel('Year', fontsize=12)
ax1.set_ylabel('New Cases', fontsize=12)
ax1.set_title('COVID-19 New Cases by Year', fontsize=14, fontweight='bold')
ax1.ticklabel_format(style='plain', axis='y')
for i, v in enumerate(yearly['New_cases']):
    ax1.text(yearly['Year'].iloc[i], v, f'{int(v):,}', 
             ha='center', va='bottom', fontsize=9)

# 사망자
ax2.bar(yearly['Year'], yearly['New_deaths'], color='crimson', alpha=0.8)
ax2.set_xlabel('Year', fontsize=12)
ax2.set_ylabel('New Deaths', fontsize=12)
ax2.set_title('COVID-19 Deaths by Year', fontsize=14, fontweight='bold')
ax2.ticklabel_format(style='plain', axis='y')
for i, v in enumerate(yearly['New_deaths']):
    ax2.text(yearly['Year'].iloc[i], v, f'{int(v):,}', 
             ha='center', va='bottom', fontsize=9)

plt.tight_layout()
plt.savefig('visualizations/1_yearly_trends.png', dpi=300, bbox_inches='tight')
print("Saved: visualizations/1_yearly_trends.png")
plt.close()

# ============================================
# 2. 국가별 TOP 10 확진자 (가로 막대)
# ============================================
print("[2] Creating top countries chart...")

top_cases = df.groupby('Country')['Cumulative_cases'].max().sort_values(ascending=True).tail(10)

fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(range(len(top_cases)), top_cases.values, color='steelblue', alpha=0.8)

ax.set_yticks(range(len(top_cases)))
ax.set_yticklabels([c[:30] for c in top_cases.index], fontsize=10)
ax.set_xlabel('Total Cases', fontsize=12)
ax.set_title('Top 10 Countries by Total COVID-19 Cases', fontsize=14, fontweight='bold')

# 값 표시
for i, v in enumerate(top_cases.values):
    ax.text(v, i, f' {int(v):,}', va='center', fontsize=9)

plt.tight_layout()
plt.savefig('visualizations/2_top_countries_cases.png', dpi=300, bbox_inches='tight')
print("Saved: visualizations/2_top_countries_cases.png")
plt.close()

# ============================================
# 3. 국가별 TOP 10 사망자 (가로 막대)
# ============================================
print("[3] Creating top deaths chart...")

top_deaths = df.groupby('Country')['Cumulative_deaths'].max().sort_values(ascending=True).tail(10)

fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(range(len(top_deaths)), top_deaths.values, color='crimson', alpha=0.8)

ax.set_yticks(range(len(top_deaths)))
ax.set_yticklabels([c[:30] for c in top_deaths.index], fontsize=10)
ax.set_xlabel('Total Deaths', fontsize=12)
ax.set_title('Top 10 Countries by Total COVID-19 Deaths', fontsize=14, fontweight='bold')

for i, v in enumerate(top_deaths.values):
    ax.text(v, i, f' {int(v):,}', va='center', fontsize=9)

plt.tight_layout()
plt.savefig('visualizations/3_top_countries_deaths.png', dpi=300, bbox_inches='tight')
print("Saved: visualizations/3_top_countries_deaths.png")
plt.close()

# ============================================
# 4. 전세계 주간 확진자 추이 (시계열)
# ============================================
print("[4] Creating global trends timeline...")

global_weekly = df.groupby('Date_reported')['New_cases'].sum().reset_index()

fig, ax = plt.subplots(figsize=(14, 6))
ax.plot(global_weekly['Date_reported'], global_weekly['New_cases'], 
        linewidth=2, color='steelblue', alpha=0.7)
ax.fill_between(global_weekly['Date_reported'], global_weekly['New_cases'], 
                alpha=0.3, color='steelblue')

ax.set_xlabel('Date', fontsize=12)
ax.set_ylabel('Weekly New Cases', fontsize=12)
ax.set_title('Global COVID-19 Weekly New Cases (2020-2026)', fontsize=14, fontweight='bold')
ax.grid(True, alpha=0.3)
plt.xticks(rotation=45)

plt.tight_layout()
plt.savefig('visualizations/4_global_timeline.png', dpi=300, bbox_inches='tight')
print("Saved: visualizations/4_global_timeline.png")
plt.close()

# ============================================
# 5. 한국 vs 주요국 비교 (시계열)
# ============================================
print("[5] Creating Korea vs major countries comparison...")

# 비교할 국가 선정
countries = ['Republic of Korea', 'United States of America', 'Japan', 
             'Germany', 'United Kingdom of Great Britain and Northern Ireland']

fig, ax = plt.subplots(figsize=(14, 6))

for country in countries:
    country_data = df[df['Country'] == country].copy()
    country_data = country_data.sort_values('Date_reported')
    
    # 국가명 단축
    label = country.replace('United States of America', 'USA') \
                   .replace('United Kingdom of Great Britain and Northern Ireland', 'UK') \
                   .replace('Republic of Korea', 'South Korea')
    
    ax.plot(country_data['Date_reported'], 
            country_data['Cumulative_cases'], 
            label=label, linewidth=2, alpha=0.8)

ax.set_xlabel('Date', fontsize=12)
ax.set_ylabel('Cumulative Cases', fontsize=12)
ax.set_title('COVID-19 Cumulative Cases: Korea vs Major Countries', fontsize=14, fontweight='bold')
ax.legend(loc='upper left', fontsize=10)
ax.grid(True, alpha=0.3)
plt.xticks(rotation=45)

plt.tight_layout()
plt.savefig('visualizations/5_korea_vs_countries.png', dpi=300, bbox_inches='tight')
print("Saved: visualizations/5_korea_vs_countries.png")
plt.close()

# ============================================
# 6. WHO 지역별 비교 (파이 차트)
# ============================================
print("[6] Creating WHO regions chart...")

# nan 제거
region_stats = df[df['WHO_region'].notna()].groupby('WHO_region')['Cumulative_cases'].max()
region_stats = region_stats[region_stats.index != 'OTHER']  # OTHER 제외

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

# 확진자
colors = sns.color_palette("husl", len(region_stats))
ax1.pie(region_stats.values, labels=region_stats.index, autopct='%1.1f%%',
        startangle=90, colors=colors)
ax1.set_title('COVID-19 Cases by WHO Region', fontsize=14, fontweight='bold')

# 사망자
region_deaths = df[df['WHO_region'].notna()].groupby('WHO_region')['Cumulative_deaths'].max()
region_deaths = region_deaths[region_deaths.index != 'OTHER']

ax2.pie(region_deaths.values, labels=region_deaths.index, autopct='%1.1f%%',
        startangle=90, colors=colors)
ax2.set_title('COVID-19 Deaths by WHO Region', fontsize=14, fontweight='bold')

plt.tight_layout()
plt.savefig('visualizations/6_who_regions.png', dpi=300, bbox_inches='tight')
print("Saved: visualizations/6_who_regions.png")
plt.close()

# ============================================
# 7. 한국 상세 분석 (복합 차트)
# ============================================
print("[7] Creating Korea detailed analysis...")

korea = df[df['Country_code'] == 'KR'].copy()
korea = korea.sort_values('Date_reported')

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 8))

# 주간 신규 확진자
ax1.bar(korea['Date_reported'], korea['New_cases'], color='steelblue', alpha=0.7)
ax1.set_ylabel('Weekly New Cases', fontsize=12)
ax1.set_title('South Korea - Weekly New Cases', fontsize=14, fontweight='bold')
ax1.grid(True, alpha=0.3)

# 누적 확진자
ax2.plot(korea['Date_reported'], korea['Cumulative_cases'], 
         linewidth=2, color='darkblue')
ax2.fill_between(korea['Date_reported'], korea['Cumulative_cases'], 
                 alpha=0.3, color='steelblue')
ax2.set_xlabel('Date', fontsize=12)
ax2.set_ylabel('Cumulative Cases', fontsize=12)
ax2.set_title('South Korea - Cumulative Cases', fontsize=14, fontweight='bold')
ax2.grid(True, alpha=0.3)

plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('visualizations/7_korea_detailed.png', dpi=300, bbox_inches='tight')
print("Saved: visualizations/7_korea_detailed.png")
plt.close()

print("\n" + "=" * 60)
print("All visualizations created successfully!")
print("Check 'visualizations' folder for PNG files")
print("=" * 60)
