import streamlit as st
import pandas as pd
from datetime import datetime
from components.cards import render_section_header

def render_repositories(profile):
    repos = profile['repositories']
    render_section_header('Repositories Portfolio', 'A filterable index of all public projects and repositories parsed from your GitHub account. Check stargazers, forks, and code languages.')
    st.markdown('Filter, sort, and explore your public code bases:')
    repo_data = []
    for r in repos:
        repo_data.append({'name': r.name, 'stars': r.stars_count, 'forks': r.forks_count, 'issues': r.open_issues_count, 'language': r.primary_language or 'Markdown/Other', 'is_fork': r.is_fork, 'license': r.license_name or 'No License', 'pushed_at': r.pushed_at, 'created_at': r.created_at, 'url': r.html_url, 'description': r.description or 'No description provided.'})
    df = pd.DataFrame(repo_data)
    if df.empty:
        st.info('No repositories found for this profile.')
        return
    col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
    with col1:
        search_query = st.text_input('Search repositories', placeholder='Enter repository name or keyword...')
    with col2:
        languages_list = ['All Languages'] + sorted(df['language'].unique().tolist())
        selected_lang = st.selectbox('Primary Language', languages_list)
    with col3:
        sort_by = st.selectbox('Sort By', ['Stars', 'Forks', 'Open Issues', 'Recent Updates', 'Creation Date'])
    with col4:
        fork_filter = st.selectbox('Type', ['All Projects', 'Originals Only', 'Forks Only'])
    df_filtered = df.copy()
    if search_query:
        df_filtered = df_filtered[df_filtered['name'].str.contains(search_query, case=False) | df_filtered['description'].str.contains(search_query, case=False)]
    if selected_lang != 'All Languages':
        df_filtered = df_filtered[df_filtered['language'] == selected_lang]
    if fork_filter == 'Originals Only':
        df_filtered = df_filtered[df_filtered['is_fork'] == False]
    elif fork_filter == 'Forks Only':
        df_filtered = df_filtered[df_filtered['is_fork'] == True]
    if sort_by == 'Stars':
        df_filtered = df_filtered.sort_values('stars', ascending=False)
    elif sort_by == 'Forks':
        df_filtered = df_filtered.sort_values('forks', ascending=False)
    elif sort_by == 'Open Issues':
        df_filtered = df_filtered.sort_values('issues', ascending=False)
    elif sort_by == 'Recent Updates':
        df_filtered = df_filtered.sort_values('pushed_at', ascending=False)
    elif sort_by == 'Creation Date':
        df_filtered = df_filtered.sort_values('created_at', ascending=False)
    st.markdown(f'**Showing {len(df_filtered)} projects**')
    
    star_svg = '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-star"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>'
    fork_svg = '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-git-fork"><circle cx="12" cy="18" r="3"/><circle cx="6" cy="6" r="3"/><circle cx="18" cy="6" r="3"/><path d="M18 9v1a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V9"/><path d="M12 12v3"/></svg>'
    alert_svg = '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-alert-circle"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>'
    scale_svg = '<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-scale"><path d="m16 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="m2 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="M7 21h10"/><path d="M12 3v18"/><path d="M3 7h18"/></svg>'
    
    for idx, row in df_filtered.iterrows():
        fork_badge = '<span style="background: rgba(245, 158, 11, 0.15); color: #f59e0b; border: 1px solid #f59e0b; padding: 2px 8px; border-radius: 12px; font-size: 11px;">Fork</span>' if row['is_fork'] else ''
        license_badge = f'<span style="background: rgba(34, 197, 94, 0.15); color: #22c55e; border: 1px solid #22c55e; padding: 2px 8px; border-radius: 12px; font-size: 11px; margin-left: 8px; display: inline-flex; align-items: center; gap: 4px;">{scale_svg} {row["license"]}</span>'
        last_updated = row['pushed_at'].strftime('%b %d, %Y') if row['pushed_at'] else 'N/A'
        html_card = f'<div class="glass-card" style="margin-bottom: 16px;"><div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap;"><div><h3 style="margin: 0; font-size: 18px; font-weight: 600;"><a href="{row["url"]}" target="_blank" style="color: #10b981; text-decoration: none;">{row["name"]}</a><span style="margin-left: 8px;">{fork_badge}</span></h3><p style="margin: 8px 0; color: #94a3b8; font-size: 13px;">{row["description"]}</p></div><div style="display: flex; gap: 16px; align-items: center;"><span style="font-size: 13px; color: #cbd5e1; display: inline-flex; align-items: center; gap: 4px; color:#f59e0b;">{star_svg} {row["stars"]}</span><span style="font-size: 13px; color: #cbd5e1; display: inline-flex; align-items: center; gap: 4px; color:#eab308;">{fork_svg} {row["forks"]}</span><span style="font-size: 13px; color: #cbd5e1; display: inline-flex; align-items: center; gap: 4px; color:#ef4444;">{alert_svg} {row["issues"]}</span></div></div><div style="margin-top: 14px; display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px;"><div style="display: flex; align-items: center;"><span style="font-size: 12px; font-weight: 600; color: #f8fafc; background: rgba(16, 185, 129, 0.15); border: 1px solid rgba(16, 185, 129, 0.3); padding: 2px 8px; border-radius: 12px;">{row["language"]}</span>{license_badge}</div><span style="font-size: 12px; color: #64748b;">Pushed: {last_updated}</span></div></div>'
        st.markdown(html_card, unsafe_allow_html=True)