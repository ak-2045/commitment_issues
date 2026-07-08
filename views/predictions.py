import streamlit as st
from analytics.forecasting import forecast_weekly_commits, forecast_repository_growth
from visualizations.charts import plot_forecasting_chart
import pandas as pd
from components.cards import render_section_header

def render_predictions(profile):
    contributions = profile['contributions']
    repos = profile['repositories']
    render_section_header('ML Activity Projections', 'Machine learning trend analysis using Ordinary Least Squares regression to project commit frequency and repository growth patterns.')
    st.markdown('Use Linear Regression models to forecast development schedules and star growth:')
    st.markdown('<br>', unsafe_allow_html=True)
    forecast_results, slope = forecast_weekly_commits(contributions)
    col1, col2 = st.columns([3, 1])
    with col1:
        st.plotly_chart(plot_forecasting_chart(contributions, forecast_results), width='stretch')
    with col2:
        trend_status = 'Declining' if slope < 0 else 'Neutral' if slope == 0 else 'Expanding'
        trend_color = '#ef4444' if slope < 0 else '#94a3b8' if slope == 0 else '#22c55e'
        st.markdown(f'<div class="glass-card" style="height: 100%;"><h4 style="margin-top:0; display:inline-block;">Trend Analytics</h4><span title="The calculated slope of historical weekly commits over time. Positive slopes indicate accelerating momentum." style="cursor:help; margin-left:6px;"><svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-info" style="display:inline-block; vertical-align:middle;"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg></span><div style="margin: 15px 0;"><span class="metric-lbl">Weekly Growth Rate</span><div style="font-size: 24px; font-weight:700; color:{trend_color}; margin-top:2px;">{slope:+.2f} Commits/Wk</div></div><div><span class="metric-lbl">Direction Status</span><div style="font-size: 16px; font-weight:600; color:{trend_color}; margin-top:2px;">{trend_status} Velocity</div></div></div>', unsafe_allow_html=True)
    st.markdown('<br>', unsafe_allow_html=True)
    render_section_header('Cumulative Star Growth Forecast', 'Star accumulation model analyzing your historical star rate to project stargazer growth over the next 6 months.')
    st.markdown('Estimates total stargazers over the next 6 months:')
    f_dates, f_stars, star_slope = forecast_repository_growth(repos)
    if f_dates:
        df_stars = pd.DataFrame({'Date': [d.strftime('%b %Y') for d in f_dates], 'Projected Total Stars': f_stars})
        col1, col2 = st.columns([1, 1])
        with col1:
            st.dataframe(df_stars.set_index('Date'), width='stretch')
        with col2:
            st.markdown(f'<div class="glass-card" style="height: 100%; display: flex; flex-direction: column; justify-content: center;"><h4 style="margin-top:0; margin-bottom:5px; display:inline-block;">Star Accumulation Rate</h4><span title="Calculated rate of stargazer increments based on repository age and community engagement." style="cursor:help; margin-left:6px;"><svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-info" style="display:inline-block; vertical-align:middle;"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg></span><span style="font-size: 24px; font-weight: 700; color: #10b981;">+{star_slope:.1f} Stars / Month</span><p style="color: #94a3b8; font-size:12px; margin-top:10px; line-height:1.4;">Model analyzes your repository creation dates and cumulative star patterns. Projections assume a continuous historical release and marketing cycle.</p></div>', unsafe_allow_html=True)
    else:
        st.info('No repositories available to estimate star growth.')