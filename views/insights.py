import streamlit as st
from analytics.profiles import generate_developer_insights
from components.cards import render_section_header

def render_insights(profile, scores):
    render_section_header('Intelligent Insights', 'Algorithmic heuristics analyzing your repository structures, release history, and developer profiles to extract strengths and habits.')
    st.markdown('Automated algorithmic audit of your coding habits, documentation, and repository architectures:')
    st.markdown('<br>', unsafe_allow_html=True)
    insights = generate_developer_insights(profile, scores)
    filter_cat = st.segmented_control('Insight Category', ['All Insights', 'Strengths', 'Warnings', 'Working Styles'], default='All Insights')
    target_category = None
    if filter_cat == 'Strengths':
        target_category = 'positive'
    elif filter_cat == 'Warnings':
        target_category = 'warning'
    elif filter_cat == 'Working Styles':
        target_category = 'info'
    filtered_insights = []
    for ins in insights:
        if target_category is None or ins['category'] == target_category:
            filtered_insights.append(ins)
    st.markdown(f'**Showing {len(filtered_insights)} observations**')
    st.markdown('<br>', unsafe_allow_html=True)
    for ins in filtered_insights:
        if ins['category'] == 'positive':
            border_color = 'rgba(16, 185, 129, 0.4)'
            tag_color = '#10b981'
            tag_label = 'Strength'
        elif ins['category'] == 'warning':
            border_color = 'rgba(245, 158, 11, 0.4)'
            tag_color = '#f59e0b'
            tag_label = 'Observation'
        else:
            border_color = 'rgba(0, 255, 135, 0.4)'
            tag_color = '#00ff87'
            tag_label = 'Habit'
        html_card = f'<div class="glass-card" style="border-left: 5px solid {tag_color}; border-color: {border_color}; margin-bottom: 16px; padding: 18px 24px;"><div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;"><h4 style="margin: 0; font-size: 16px; font-weight: 600; color: #f8fafc;">{ins["title"]}</h4><div style="display: flex; gap: 8px; align-items: center;"><span style="font-size: 11px; font-weight: 600; text-transform: uppercase; color: {tag_color}; border: 1px solid {border_color}; padding: 2px 8px; border-radius: 12px; background: rgba(0,0,0,0.1);">{tag_label}</span><span style="font-size: 12px; font-weight: 700; color: #cbd5e1; background: rgba(255,255,255,0.04); padding: 2px 8px; border-radius: 4px;">{ins["value"]}</span></div></div><p style="margin: 8px 0 0 0; color: #cbd5e1; font-size: 13px; line-height: 1.5;">{ins["description"]}</p></div>'
        st.markdown(html_card, unsafe_allow_html=True)