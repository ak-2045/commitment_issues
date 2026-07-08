import streamlit as st
from datetime import datetime
from components.cards import render_developer_banner, render_metric_card, render_section_header
from reports.data_exporter import export_to_json, export_to_csv, export_to_excel
from reports.pdf_generator import generate_pdf_report
from analytics.profiles import generate_developer_insights
from visualizations.charts import plot_contribution_heatmap

def render_overview(profile, scores):
    user = profile['user']
    render_developer_banner(user, scores)
    st.markdown('<br>', unsafe_allow_html=True)
    
    render_section_header('Developer Contribution Board', 'A 52-week calendar mapping your daily code saves. Brighter emerald squares reflect higher commit frequency. It is basically a digital art canvas representing your daily focus.')
    daily_contribs = profile.get('daily_contributions', [])
    fig_heatmap = plot_contribution_heatmap(daily_contribs)
    st.plotly_chart(fig_heatmap, width='stretch', config={'displayModeBar': False})
    st.markdown('<br>', unsafe_allow_html=True)
    
    render_section_header('Executive Scorecard', 'High-level index ratings scoring your codebase consistency, polyglot technology options, and burnout indicators calculated directly from historical commit frequencies.')
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_metric_card('Activity Index', f"{scores['activity_score']}/100", 'zap', help_text='A log-weighted audit of your coding footprint. Commits get normal points, Pull Requests get a 4x multiplier because alignment is hard, and issues get a 2x weight because triaging matters. This index rewards quality product builders.')
    with col2:
        render_metric_card('Consistency Score', f"{scores['consistency_score']}/100", 'calendar', help_text='Measures how evenly distributed your commits are over the last 52 weeks. If you write code steadily every week, your score is 100. If you write 1,000 commits in one caffeinated weekend and hibernate for six months, it drops. Sleep well, code steadily.')
    with col3:
        render_metric_card('Language Diversity', f"{scores['lang_diversity_score']}/100", 'code', help_text='Shannon Entropy calculation mapping the complexity of your technology choices. High diversity shows adaptability across tech stacks, while a low score indicates laser focus in a single programming language.')
    with col4:
        render_metric_card('Burnout Index', f"{scores['burnout_score']}/100", 'flame', help_text='Early warning monitor for developer fatigue. We analyze how often you commit after 10 PM, your weekend push weight, and your longest consecutive day streak without rest. If you code all day and night, you should touch grass.')
    st.markdown('<br>', unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)
    with col1:
        render_metric_card('Total Commits', scores['total_commits'], 'git-commit', help_text='The absolute count of commits saved inside the database. Each represents a physical save point in your codebase, showing the progression of your repository features.')
    with col2:
        render_metric_card('Pull Requests', scores['total_prs'], 'git-pull-request', help_text='Total pull request contributions saved. Pull Requests represent the pinnacle of professional collaboration, code reviews, and integration quality checks.')
    with col3:
        render_metric_card('Issues Triaged', scores['total_issues'], 'alert-circle', help_text='Total issue discussions created or triaged. Triaging issues, filing bug logs, and planning software tickets represent your management and organization footprint.')
    st.markdown('<br>', unsafe_allow_html=True)
    
    render_section_header('Recent Repository Activity', 'Your top three recently pushed code repositories, showcasing active programming languages, community stargazers, and latest update timestamps.')
    repos = sorted(profile['repositories'], key=lambda x: x.updated_at or datetime.min, reverse=True)[:3]
    recent_html = '<div class="glass-card"><h4 style="margin-top:0; margin-bottom:15px;">Recently Active Repositories</h4>'
    for r in repos:
        updated_str = r.updated_at.strftime('%b %d, %Y') if r.updated_at else 'Recent'
        lang_tag = f'<span style="background:rgba(16, 185, 129, 0.1); border:1px solid rgba(16, 185, 129, 0.3); color:#10b981; padding:2px 8px; border-radius:4px; font-size:11px; font-weight:600; margin-left:10px;">{r.primary_language}</span>' if r.primary_language else ''
        desc = r.description or "No description provided."
        recent_html += f'<div style="padding: 12px 0; border-bottom: 1px solid rgba(16, 185, 129, 0.08); display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;"><div><span style="font-weight:700; color:#10b981; font-size:15px;">{r.name}</span>{lang_tag}<div style="font-size:12px; color:#cbd5e1; margin-top:4px;">{desc}</div></div><div style="text-align: right; font-size:12px; color:#94a3b8;"><div>★ {r.stars_count} stars</div><div style="margin-top:4px; font-size:11px;">Pushed: {updated_str}</div></div></div>'
    recent_html += '</div>'
    st.markdown(recent_html, unsafe_allow_html=True)
    st.markdown('<br>', unsafe_allow_html=True)
    
    render_section_header('Export Developer Dossier', 'Generate and download standard compliance reports summarizing your developer footprint, strengths, and recommendations in Excel, CSV, or PDF format.')
    st.markdown('Generate and download compliance reports summarizing your developer footprint, strengths, and recommendations:')
    col1, col2, col3, col4 = st.columns(4)
    json_bytes = export_to_json(profile)
    csv_bytes = export_to_csv(profile)
    excel_bytes = export_to_excel(profile)
    insights = generate_developer_insights(profile, scores)
    pdf_bytes = generate_pdf_report(profile, scores, insights)
    with col1:
        st.download_button(label='Compile PDF Report', data=pdf_bytes, file_name=f'{user.username}_analytics_report.pdf', mime='application/pdf', width='stretch')
    with col2:
        st.download_button(label='Export Excel (XLSX)', data=excel_bytes, file_name=f'{user.username}_dossier.xlsx', mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', width='stretch')
    with col3:
        st.download_button(label='Export Repos (CSV)', data=csv_bytes, file_name=f'{user.username}_repos.csv', mime='text/csv', width='stretch')
    with col4:
        st.download_button(label='Export Raw (JSON)', data=json_bytes, file_name=f'{user.username}_raw_data.json', mime='application/json', width='stretch')