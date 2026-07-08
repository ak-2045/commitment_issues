import streamlit as st
import pandas as pd
from analytics.metrics import calculate_repo_metrics
from visualizations.charts import plot_repo_bubble
from components.cards import render_section_header

def render_health(profile):
    repos = profile['repositories']
    render_section_header('Repository Health & Quality Index', 'An engineering audit measuring repository release patterns, codebase complexity, stars, forks, and code longevity indexes.')
    st.markdown('Audit codebase structure, maintenance history, and documentation standards:')
    st.markdown('<br>', unsafe_allow_html=True)
    st.plotly_chart(plot_repo_bubble(repos), width='stretch')
    st.markdown('<br>', unsafe_allow_html=True)
    
    render_section_header('Repository Audit Ledger', 'Calculated repository metrics evaluating code documentation standards, release stability, update frequency, and bus factors.')
    rows = []
    for r in repos:
        if not r.is_fork:
            scores = calculate_repo_metrics(r)
            rows.append({'Repository': r.name, 'Quality Index': f"{scores['quality_index']}/100", 'Maintenance Score': f"{scores['maintenance_score']}/100", 'Stability Score': f"{scores['stability_score']}/100", 'Community Score': f"{scores['community_score']}/100", 'Bus Factor': scores['bus_factor']})
    if rows:
        df_health = pd.DataFrame(rows)
        st.dataframe(df_health.set_index('Repository'), width='stretch')
    else:
        st.info('No original repositories found to audit.')