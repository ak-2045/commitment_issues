import streamlit as st
import pandas as pd
from services.recommender import get_recommendations
from services.db_service import get_watchlist, add_to_watchlist, remove_from_watchlist
from components.cards import render_section_header

def render_open_source(profile):
    user = profile['user']
    token = st.session_state.get('token')
    render_section_header('Open Source Discovery Engine', 'An AI recommendation system that matches public open-source codebases to your profile based on language share and difficulty preferences.')
    st.markdown('Discover matching open-source codebases, evaluate contribution readiness, and track your bookmark list:')
    st.markdown('<br>', unsafe_allow_html=True)
    tab1, tab2 = st.tabs(['AI Recommendations', 'My Watchlist'])
    if 'recommendations' not in st.session_state or st.session_state.get('recommender_username') != user.username:
        with st.spinner('Analyzing profile languages & fetching matched projects...'):
            recs = get_recommendations(profile, token=token)
            st.session_state['recommendations'] = recs
            st.session_state['recommender_username'] = user.username
    recs = st.session_state['recommendations']
    with tab1:
        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            languages = ['All Languages'] + sorted(list(set([r['primary_language'] for r in recs])))
            filter_lang = st.selectbox('Language Filter', languages)
        with col2:
            filter_diff = st.selectbox('Difficulty Level', ['All Levels', 'Beginner Friendly', 'Intermediate', 'Advanced'])
        with col3:
            sort_by = st.selectbox('Rank Recommendations', ['Open Source Score', 'PR Acceptance Probability', 'Stars'])
        filtered_recs = recs.copy()
        if filter_lang != 'All Languages':
            filtered_recs = [r for r in filtered_recs if r['primary_language'] == filter_lang]
        if filter_diff != 'All Levels':
            filtered_recs = [r for r in filtered_recs if r['difficulty_level'] == filter_diff]
        if sort_by == 'Open Source Score':
            filtered_recs.sort(key=lambda x: x['open_source_score'], reverse=True)
        elif sort_by == 'PR Acceptance Probability':
            filtered_recs.sort(key=lambda x: x['pr_acceptance_probability'], reverse=True)
        elif sort_by == 'Stars':
            filtered_recs.sort(key=lambda x: x['stars'], reverse=True)
        st.markdown(f'**Discovered {len(filtered_recs)} opportunities**')
        st.markdown('<br>', unsafe_allow_html=True)
        for item in filtered_recs:
            diff_color = '#22c55e'
            if item['difficulty_level'] == 'Advanced':
                diff_color = '#ef4444'
            elif item['difficulty_level'] == 'Intermediate':
                diff_color = '#f59e0b'
            card_html = f'<div class="glass-card" style="margin-bottom: 20px;"><div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap;"><div><h3 style="margin:0; font-size:18px; font-weight:700;"><a href="{item["repo_url"]}" target="_blank" style="color:#10b981; text-decoration:none;">{item["repo_full_name"]}</a></h3><p style="margin: 8px 0; color:#cbd5e1; font-size:13px; line-height:1.5;">{item["description"]}</p></div><div style="display: flex; gap: 10px; align-items: center; flex-wrap: wrap;"><span style="font-size:11px; font-weight:600; text-transform:uppercase; color:{diff_color}; border:1px solid {diff_color}; padding:2px 8px; border-radius:12px; background: rgba(0,0,0,0.1);">{item["difficulty_level"]}</span><span style="font-size:12px; font-weight:700; color:#14b8a6; background: rgba(20,184,166,0.1); border:1px solid rgba(20,184,166,0.3); padding:2px 8px; border-radius:4px;">OS Score: {item["open_source_score"]}/100</span></div></div><div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 12px; margin: 15px 0; padding: 12px; background: rgba(255,255,255,0.02); border-radius: 8px; border: 1px solid rgba(255,255,255,0.04);"><div><div class="metric-lbl" style="font-size: 11px;">PR Acceptance Odds</div><div style="font-size: 16px; font-weight: 700; color: #22c55e;">{item["pr_acceptance_probability"]}%</div></div><div><div class="metric-lbl" style="font-size: 11px;">Good First Issues</div><div style="font-size: 16px; font-weight: 700; color: #eab308;">{item["good_first_issues"]}</div></div><div><div class="metric-lbl" style="font-size: 11px;">Open PR Cycles</div><div style="font-size: 16px; font-weight: 700; color: #94a3b8;">{item["open_prs"]}</div></div><div><div class="metric-lbl" style="font-size: 11px;">Resolution Time</div><div style="font-size: 16px; font-weight: 700; color: #cbd5e1;">{item["issue_resolution_time_days"]} Days</div></div></div><div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-top: 10px;"><div style="font-size:12px; color:#94a3b8;"><i data-lucide="sparkles" style="width:12px; height:12px; display:inline-block; vertical-align:middle; margin-right:4px;"></i><b>AI Match:</b> {item["fit_reason"]}</div></div></div>'
            st.markdown(card_html, unsafe_allow_html=True)
            btn_key = f"watch_{item['repo_full_name'].replace('/', '_')}"
            if st.button(f"Bookmark {item['repo_full_name']}", key=btn_key):
                db_data = {'repo_full_name': item['repo_full_name'], 'repo_url': item['repo_url'], 'description': item['description'], 'primary_language': item['primary_language'], 'stars': item['stars'], 'forks': item['forks'], 'difficulty_level': item['difficulty_level']}
                add_to_watchlist(user.id, db_data)
                st.toast(f"Bookmarked {item['repo_full_name']} to watchlist!", icon='ℹ️')
    with tab2:
        watchlist = get_watchlist(user.id)
        if not watchlist:
            st.info('Your watchlist is currently empty. Bookmark repositories from the AI Recommendations tab.')
        else:
            st.markdown(f'**Tracking {len(watchlist)} bookmarked repositories**')
            st.markdown('<br>', unsafe_allow_html=True)
            for item in watchlist:
                diff_color = '#22c55e'
                if item.difficulty_level == 'Advanced':
                    diff_color = '#ef4444'
                elif item.difficulty_level == 'Intermediate':
                    diff_color = '#f59e0b'
                st.markdown(f'<div class="glass-card" style="margin-bottom: 12px; padding: 18px 24px;"><div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;"><h3 style="margin:0; font-size:16px; font-weight:700;"><a href="{item.repo_url}" target="_blank" style="color:#10b981; text-decoration:none;">{item.repo_full_name}</a></h3><div style="display: flex; gap: 8px; align-items: center;"><span style="font-size:11px; font-weight:600; text-transform:uppercase; color:{diff_color}; border:1px solid {diff_color}; padding:2px 8px; border-radius:12px;">{item.difficulty_level}</span><span style="font-size:12px; font-weight:600; color:#cbd5e1; background: rgba(16,185,129,0.1); padding: 2px 8px; border-radius:4px;">{item.primary_language}</span></div></div><p style="margin: 8px 0 0 0; color:#cbd5e1; font-size:13px;">{item.description}</p></div>', unsafe_allow_html=True)
                del_key = f"del_{item.repo_full_name.replace('/', '_')}"
                if st.button(f'Remove Bookmark', key=del_key):
                    remove_from_watchlist(user.id, item.repo_full_name)
                    st.toast(f'Removed {item.repo_full_name} from watchlist.')
                    st.rerun()