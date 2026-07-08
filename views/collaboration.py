import streamlit as st
from visualizations.static_plots import generate_collaboration_network
from components.cards import render_section_header

def render_collaboration(profile):
    user = profile['user']
    repos = profile['repositories']
    contributions = profile['contributions']
    render_section_header('Collaboration Network & Open Source', 'An interactive footprint of your co-developer connections, ticket resolutions, and pull request outcomes.')
    st.markdown('Analyze contribution connections, pull requests, and co-collaborator integrations:')
    st.markdown('<br>', unsafe_allow_html=True)
    
    render_section_header('Contributor Connection Network', 'A visual graph mapping connections between your profile, your top five repositories, and top contributors who active-pushed commits to the same projects.')
    fig_net = generate_collaboration_network(user.username, repos)
    st.pyplot(fig_net)
    st.markdown('<br>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    prs = [c for c in contributions if c.type == 'pull_request']
    merged_prs = len([p for p in prs if p.state == 'merged'])
    open_prs = len([p for p in prs if p.state == 'open'])
    closed_prs = len([p for p in prs if p.state == 'closed'])
    issues = [c for c in contributions if c.type == 'issue']
    closed_issues = len([i for i in issues if i.state == 'closed'])
    open_issues = len([i for i in issues if i.state == 'open'])
    
    with col1:
        st.markdown(f'<div class="glass-card" style="height: 100%;"><h3 style="margin-top:0; display:inline-block;">Pull Request Pipeline</h3><span title="The absolute distribution of your code proposal states. Merged requests indicate clean integrations." style="cursor:help; margin-left:6px;"><svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-info" style="display:inline-block; vertical-align:middle;"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg></span><div style="margin-top: 15px;"><div style="display: flex; justify-content: space-between; margin-bottom: 8px;"><span style="color:#cbd5e1;">Merged Pull Requests</span><span style="font-weight:700; color:#22c55e;">{merged_prs}</span></div><div style="display: flex; justify-content: space-between; margin-bottom: 8px;"><span style="color:#cbd5e1;">Open Pull Requests</span><span style="font-weight:700; color:#eab308;">{open_prs}</span></div><div style="display: flex; justify-content: space-between;"><span style="color:#cbd5e1;">Closed Pull Requests</span><span style="font-weight:700; color:#94a3b8;">{closed_prs}</span></div></div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="glass-card" style="height: 100%;"><h3 style="margin-top:0; display:inline-block;">Issue Triaging Log</h3><span title="Calculates resolved versus open ticket requests you opened or collaborated on." style="cursor:help; margin-left:6px;"><svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-info" style="display:inline-block; vertical-align:middle;"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg></span><div style="margin-top: 15px;"><div style="display: flex; justify-content: space-between; margin-bottom: 8px;"><span style="color:#cbd5e1;">Open Issues</span><span style="font-weight:700; color:#ef4444;">{open_issues}</span></div><div style="display: flex; justify-content: space-between;"><span style="color:#cbd5e1;">Resolved/Closed Issues</span><span style="font-weight:700; color:#22c55e;">{closed_issues}</span></div></div></div>', unsafe_allow_html=True)