import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# 페이지 설정
st.set_page_config(
    page_title="COVID-19 Global Dashboard",
    page_icon="🦠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 데이터 로드 (캐싱으로 성능 향상)
@st.cache_data
def load_data():
    df = pd.read_csv('data_processed/covid_cleaned.csv')
    df['Date_reported'] = pd.to_datetime(df['Date_reported'])
    return df

# 데이터 로드
df = load_data()

# ============================================
# 사이드바
# ============================================
st.sidebar.title("🦠 COVID-19 Dashboard")
st.sidebar.markdown("---")

# 페이지 선택
page = st.sidebar.radio(
    "Select Page",
    ["🌍 Global Overview", "🇰🇷 South Korea", "📊 Country Comparison", "📈 Time Series Analysis"]
)

st.sidebar.markdown("---")

# 날짜 범위 선택
st.sidebar.subheader("Date Range Filter")
min_date = df['Date_reported'].min().date()
max_date = df['Date_reported'].max().date()

date_range = st.sidebar.date_input(
    "Select date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# 날짜 필터 적용
if len(date_range) == 2:
    start_date, end_date = date_range
    df_filtered = df[(df['Date_reported'].dt.date >= start_date) & 
                     (df['Date_reported'].dt.date <= end_date)]
else:
    df_filtered = df

st.sidebar.markdown("---")
st.sidebar.info(f"📅 Data: {min_date} ~ {max_date}")
st.sidebar.info(f"🌏 Countries: {df['Country'].nunique()}")

# ============================================
# 페이지 1: Global Overview
# ============================================
if page == "🌍 Global Overview":
    st.title("🌍 COVID-19 Global Overview")
    st.markdown("---")
    
    # KPI 메트릭
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_cases = df_filtered.groupby('Country')['Cumulative_cases'].max().sum()
        st.metric("Total Cases", f"{total_cases:,}")
    
    with col2:
        total_deaths = df_filtered.groupby('Country')['Cumulative_deaths'].max().sum()
        st.metric("Total Deaths", f"{total_deaths:,}")
    
    with col3:
        cfr = (total_deaths / total_cases * 100) if total_cases > 0 else 0
        st.metric("Case Fatality Rate", f"{cfr:.2f}%")
    
    with col4:
        countries = df_filtered['Country'].nunique()
        st.metric("Reporting Countries", f"{countries}")
    
    st.markdown("---")
    
    # 연도별 추이
    st.subheader("📊 Yearly Trends")
    
    yearly = df_filtered.groupby('Year').agg({
        'New_cases': 'sum',
        'New_deaths': 'sum'
    }).reset_index()
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_cases = px.bar(
            yearly, 
            x='Year', 
            y='New_cases',
            title='New Cases by Year',
            labels={'New_cases': 'New Cases', 'Year': 'Year'},
            color='New_cases',
            color_continuous_scale='Blues'
        )
        fig_cases.update_layout(showlegend=False)
        st.plotly_chart(fig_cases, use_container_width=True)
    
    with col2:
        fig_deaths = px.bar(
            yearly, 
            x='Year', 
            y='New_deaths',
            title='Deaths by Year',
            labels={'New_deaths': 'Deaths', 'Year': 'Year'},
            color='New_deaths',
            color_continuous_scale='Reds'
        )
        fig_deaths.update_layout(showlegend=False)
        st.plotly_chart(fig_deaths, use_container_width=True)
    
    st.markdown("---")
    
    # Top 10 국가
    st.subheader("🏆 Top 10 Countries")
    
    tab1, tab2 = st.tabs(["By Cases", "By Deaths"])
    
    with tab1:
        top_cases = df_filtered.groupby('Country')['Cumulative_cases'].max().sort_values(ascending=False).head(10)
        
        fig = px.bar(
            x=top_cases.values,
            y=[name[:30] for name in top_cases.index],
            orientation='h',
            title='Top 10 Countries by Total Cases',
            labels={'x': 'Total Cases', 'y': 'Country'},
            color=top_cases.values,
            color_continuous_scale='Blues'
        )
        fig.update_layout(showlegend=False, yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        top_deaths = df_filtered.groupby('Country')['Cumulative_deaths'].max().sort_values(ascending=False).head(10)
        
        fig = px.bar(
            x=top_deaths.values,
            y=[name[:30] for name in top_deaths.index],
            orientation='h',
            title='Top 10 Countries by Total Deaths',
            labels={'x': 'Total Deaths', 'y': 'Country'},
            color=top_deaths.values,
            color_continuous_scale='Reds'
        )
        fig.update_layout(showlegend=False, yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # WHO 지역별 분포
    st.subheader("🌏 Distribution by WHO Region")
    
    region_stats = df_filtered[df_filtered['WHO_region'].notna()].groupby('WHO_region').agg({
        'Cumulative_cases': 'max',
        'Cumulative_deaths': 'max'
    }).reset_index()
    region_stats = region_stats[region_stats['WHO_region'] != 'OTHER']
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.pie(
            region_stats,
            values='Cumulative_cases',
            names='WHO_region',
            title='Cases by WHO Region',
            hole=0.3
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = px.pie(
            region_stats,
            values='Cumulative_deaths',
            names='WHO_region',
            title='Deaths by WHO Region',
            hole=0.3
        )
        st.plotly_chart(fig, use_container_width=True)

# ============================================
# 페이지 2: South Korea
# ============================================
elif page == "🇰🇷 South Korea":
    st.title("🇰🇷 South Korea COVID-19 Analysis")
    st.markdown("---")
    
    korea = df_filtered[df_filtered['Country_code'] == 'KR'].copy()
    korea = korea.sort_values('Date_reported')
    
    if len(korea) > 0:
        # KPI
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Cases", f"{korea['Cumulative_cases'].max():,}")
        
        with col2:
            st.metric("Total Deaths", f"{korea['Cumulative_deaths'].max():,}")
        
        with col3:
            cfr = (korea['Cumulative_deaths'].max() / korea['Cumulative_cases'].max() * 100)
            st.metric("Case Fatality Rate", f"{cfr:.2f}%")
        
        with col4:
            peak_cases = korea['New_cases'].max()
            st.metric("Peak Weekly Cases", f"{int(peak_cases):,}")
        
        st.markdown("---")
        
        # 시계열 차트
        st.subheader("📈 Timeline")
        
        tab1, tab2 = st.tabs(["Weekly New Cases", "Cumulative Cases"])
        
        with tab1:
            fig = px.bar(
                korea,
                x='Date_reported',
                y='New_cases',
                title='South Korea - Weekly New Cases',
                labels={'Date_reported': 'Date', 'New_cases': 'New Cases'}
            )
            fig.update_traces(marker_color='steelblue')
            st.plotly_chart(fig, use_container_width=True)
        
        with tab2:
            fig = px.area(
                korea,
                x='Date_reported',
                y='Cumulative_cases',
                title='South Korea - Cumulative Cases',
                labels={'Date_reported': 'Date', 'Cumulative_cases': 'Cumulative Cases'}
            )
            fig.update_traces(line_color='darkblue', fillcolor='lightblue')
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # 월별 통계
        st.subheader("📅 Monthly Statistics")
        
        korea_monthly = korea.groupby('Month').agg({
            'New_cases': 'sum',
            'New_deaths': 'sum'
        }).reset_index()
        
        month_names = {1: 'Jan', 2: 'Feb', 3: 'Mar', 4: 'Apr', 5: 'May', 6: 'Jun',
                      7: 'Jul', 8: 'Aug', 9: 'Sep', 10: 'Oct', 11: 'Nov', 12: 'Dec'}
        korea_monthly['Month_name'] = korea_monthly['Month'].map(month_names)
        
        fig = px.bar(
            korea_monthly,
            x='Month_name',
            y=['New_cases', 'New_deaths'],
            title='Monthly Cases and Deaths',
            labels={'value': 'Count', 'Month_name': 'Month'},
            barmode='group'
        )
        st.plotly_chart(fig, use_container_width=True)
        
    else:
        st.warning("No data available for South Korea in the selected date range.")

# ============================================
# 페이지 3: Country Comparison
# ============================================
elif page == "📊 Country Comparison":
    st.title("📊 Country Comparison")
    st.markdown("---")
    
    # 국가 선택
    all_countries = sorted(df['Country'].unique().tolist())
    
    default_countries = ['Republic of Korea', 'United States of America', 'Japan', 
                        'China', 'Germany']
    default_countries = [c for c in default_countries if c in all_countries]
    
    selected_countries = st.multiselect(
        "Select countries to compare (max 5)",
        all_countries,
        default=default_countries[:5],
        max_selections=5
    )
    
    if len(selected_countries) > 0:
        st.markdown("---")
        
        # 비교 메트릭
        st.subheader("📊 Comparison Metrics")
        
        comparison_data = []
        for country in selected_countries:
            country_data = df_filtered[df_filtered['Country'] == country]
            if len(country_data) > 0:
                comparison_data.append({
                    'Country': country[:30],
                    'Total Cases': country_data['Cumulative_cases'].max(),
                    'Total Deaths': country_data['Cumulative_deaths'].max(),
                    'CFR (%)': (country_data['Cumulative_deaths'].max() / 
                               country_data['Cumulative_cases'].max() * 100) 
                               if country_data['Cumulative_cases'].max() > 0 else 0
                })
        
        comparison_df = pd.DataFrame(comparison_data)
        st.dataframe(comparison_df, use_container_width=True, hide_index=True)
        
        st.markdown("---")
        
        # 시계열 비교
        st.subheader("📈 Timeline Comparison")
        
        tab1, tab2 = st.tabs(["Cumulative Cases", "Weekly New Cases"])
        
        with tab1:
            fig = go.Figure()
            
            for country in selected_countries:
                country_data = df_filtered[df_filtered['Country'] == country].sort_values('Date_reported')
                fig.add_trace(go.Scatter(
                    x=country_data['Date_reported'],
                    y=country_data['Cumulative_cases'],
                    mode='lines',
                    name=country[:20],
                    line=dict(width=2)
                ))
            
            fig.update_layout(
                title='Cumulative Cases Comparison',
                xaxis_title='Date',
                yaxis_title='Cumulative Cases',
                hovermode='x unified'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with tab2:
            fig = go.Figure()
            
            for country in selected_countries:
                country_data = df_filtered[df_filtered['Country'] == country].sort_values('Date_reported')
                fig.add_trace(go.Scatter(
                    x=country_data['Date_reported'],
                    y=country_data['New_cases'],
                    mode='lines',
                    name=country[:20],
                    line=dict(width=2)
                ))
            
            fig.update_layout(
                title='Weekly New Cases Comparison',
                xaxis_title='Date',
                yaxis_title='New Cases',
                hovermode='x unified'
            )
            st.plotly_chart(fig, use_container_width=True)
        
    else:
        st.info("👆 Please select at least one country to compare.")

# ============================================
# 페이지 4: Time Series Analysis
# ============================================
elif page == "📈 Time Series Analysis":
    st.title("📈 Global Time Series Analysis")
    st.markdown("---")
    
    # 전세계 추이
    st.subheader("🌍 Global Weekly Trends")
    
    global_weekly = df_filtered.groupby('Date_reported').agg({
        'New_cases': 'sum',
        'New_deaths': 'sum'
    }).reset_index()
    
    tab1, tab2 = st.tabs(["New Cases", "Deaths"])
    
    with tab1:
        fig = px.area(
            global_weekly,
            x='Date_reported',
            y='New_cases',
            title='Global Weekly New Cases',
            labels={'Date_reported': 'Date', 'New_cases': 'New Cases'}
        )
        fig.update_traces(line_color='steelblue', fillcolor='lightblue')
        st.plotly_chart(fig, use_container_width=True)
        
        # 피크 정보
        peak_idx = global_weekly['New_cases'].idxmax()
        peak_date = global_weekly.loc[peak_idx, 'Date_reported']
        peak_value = global_weekly.loc[peak_idx, 'New_cases']
        
        st.info(f"📍 Peak: {peak_date.strftime('%Y-%m-%d')} with {int(peak_value):,} cases")
    
    with tab2:
        fig = px.area(
            global_weekly,
            x='Date_reported',
            y='New_deaths',
            title='Global Weekly Deaths',
            labels={'Date_reported': 'Date', 'New_deaths': 'Deaths'}
        )
        fig.update_traces(line_color='crimson', fillcolor='lightcoral')
        st.plotly_chart(fig, use_container_width=True)
        
        # 피크 정보
        peak_idx = global_weekly['New_deaths'].idxmax()
        peak_date = global_weekly.loc[peak_idx, 'Date_reported']
        peak_value = global_weekly.loc[peak_idx, 'New_deaths']
        
        st.info(f"📍 Peak: {peak_date.strftime('%Y-%m-%d')} with {int(peak_value):,} deaths")
    
    st.markdown("---")
    
    # 히트맵 (연도별 월별 케이스)
    st.subheader("🔥 Heatmap: Cases by Year and Month")
    
    heatmap_data = df_filtered.groupby(['Year', 'Month'])['New_cases'].sum().reset_index()
    heatmap_pivot = heatmap_data.pivot(index='Year', columns='Month', values='New_cases')
    
    fig = px.imshow(
        heatmap_pivot,
        labels=dict(x="Month", y="Year", color="New Cases"),
        x=['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
        y=heatmap_pivot.index,
        color_continuous_scale='Blues',
        aspect="auto"
    )
    fig.update_layout(title="COVID-19 Cases Heatmap")
    st.plotly_chart(fig, use_container_width=True)

# ============================================
# Footer
# ============================================
st.sidebar.markdown("---")
st.sidebar.markdown("### 📝 Data Source")
st.sidebar.info("WHO COVID-19 Global Data")
st.sidebar.markdown("### ⚠️ Note")
st.sidebar.warning("Data may have limitations due to varying reporting practices across countries.")
