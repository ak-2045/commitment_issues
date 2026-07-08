import streamlit as st
from visualizations.charts import plot_commits_timeline_with_ma, plot_weekday_activity, plot_hourly_heatmap
from components.cards import render_section_header

def render_contributions(profile):
    contributions = profile['contributions']
    render_section_header('Contribution Analytics', 'An interactive audit of your contribution timeline, commit patterns, timezone habits, and code churn volumes.')
    st.markdown('Examine developer activity velocity, cycles, and code volume patterns:')
    st.markdown('<br>', unsafe_allow_html=True)
    
    render_section_header('Daily Commit Activity & Moving Average', 'A chronological bar chart of daily commit counts overlaid with a 14-day rolling moving average. Helpful for identifying periods of peak momentum and project transitions.')
    st.plotly_chart(plot_commits_timeline_with_ma(contributions), width='stretch')
    st.markdown('<br>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        render_section_header('Weekday Distribution', 'A bar chart breaking down your contribution habits by day of the week. Reveals whether you build steadily during workdays or pull massive caffeinated weekend sprints.')
        st.plotly_chart(plot_weekday_activity(contributions), width='stretch')
    with col2:
        render_section_header('Hourly Heatmap Grid', 'A 24-hour grid showing what hours of the day you push code. Highlights your peak focus windows and points out whether you are coding past midnight.')
        st.plotly_chart(plot_hourly_heatmap(contributions), width='stretch')
    st.markdown('<br>', unsafe_allow_html=True)
    
    commits = [c for c in contributions if c.type == 'commit']
    total_added = sum((c.lines_added for c in commits if c.lines_added is not None))
    total_deleted = sum((c.lines_deleted for c in commits if c.lines_deleted is not None))
    total_churn = total_added + total_deleted
    
    render_section_header('Development Footprint Volume', 'A detailed breakdown of code churn. Tracks lines added versus lines deleted, and calculates your Refactoring Efficiency Ratio (deleted lines divided by added lines).')
    st.markdown(f'<div class="glass-card"><h4 style="margin-top:0;">Development Footprint Volume</h4><div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 16px; margin-top: 14px;"><div><div class="metric-lbl">Lines Added</div><div style="font-size: 20px; font-weight: 700; color: #22c55e;">+{total_added:,}</div></div><div><div class="metric-lbl">Lines Deleted</div><div style="font-size: 20px; font-weight: 700; color: #ef4444;">-{total_deleted:,}</div></div><div><div class="metric-lbl">Total Code Volume (Churn)</div><div style="font-size: 20px; font-weight: 700; color: #10b981;">{total_churn:,}</div></div><div><div class="metric-lbl">Refactor Efficiency Ratio</div><div style="font-size: 20px; font-weight: 700; color: #00ff87;">{(total_deleted / total_added * 100 if total_added > 0 else 0):.1f}%</div></div></div></div>', unsafe_allow_html=True)