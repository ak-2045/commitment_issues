import streamlit as st
from visualizations.charts import plot_language_donut
from visualizations.static_plots import generate_technology_tree
from components.cards import render_section_header

def render_languages(profile):
    repos = profile['repositories']
    render_section_header('Technology Stack & Languages', 'Detailed analysis of your developer codebase languages, allocations, and dependency hierarchies.')
    st.markdown('Detailed breakdown of your development languages and codebase classifications:')
    st.markdown('<br>', unsafe_allow_html=True)
    col1, col2 = st.columns([1, 1])
    with col1:
        st.plotly_chart(plot_language_donut(repos), width='stretch')
    with col2:
        lang_bytes = {}
        for r in repos:
            if r.languages:
                for lang, bytes_count in r.languages.items():
                    lang_bytes[lang] = lang_bytes.get(lang, 0) + bytes_count
        if lang_bytes:
            total_bytes = sum(lang_bytes.values())
            sorted_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)
            render_section_header('Byte Allocation', 'The precise footprint of your codebase measured in absolute byte size across your top programming languages.')
            for lang, count in sorted_langs[:8]:
                percentage = count / total_bytes * 100
                st.markdown(f'<div style="margin-bottom: 12px;"><div style="display: flex; justify-content: space-between; font-size: 14px; margin-bottom: 4px;"><span style="font-weight:600; color:#cbd5e1;">{lang}</span><span style="color:#94a3b8;">{count:,} Bytes ({percentage:.1f}%)</span></div><div style="width: 100%; height: 6px; border-radius: 3px; background: #0a0f1d; border: 1px solid rgba(16, 185, 129, 0.08); overflow: hidden;"><div style="background: linear-gradient(90deg, #10b981, #00ff87); height: 100%; width: {percentage}%;"></div></div></div>', unsafe_allow_html=True)
        else:
            st.info('No detailed code volume bytes recorded.')
    st.markdown('<br>', unsafe_allow_html=True)
    render_section_header('Technology Tree', 'A structural dependency diagram displaying how language classification layers link to your repository assets.')
    st.markdown('Structural diagram showing how language layers link to repositories:')
    fig_tree = generate_technology_tree(repos)
    st.pyplot(fig_tree)