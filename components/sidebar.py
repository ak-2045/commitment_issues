import streamlit as st

def extract_username(input_string):
    s = input_string.strip()
    if not s:
        return ''
    if 'github.com/' in s:
        parts = s.split('github.com/')
        if len(parts) > 1:
            sub_parts = parts[1].strip('/').split('/')
            if sub_parts:
                return sub_parts[0]
    return s.strip('/').split('/')[-1]

def render_sidebar():
    st.sidebar.markdown('\n        <div style="padding: 10px 0 20px 0; text-align: left;">\n            <h1 style="margin: 0; font-size: 26px; font-weight: 700; display: flex; align-items: center; gap: 10px;">\n                <span class="gradient-text">Commitment Issues</span>\n            </h1>\n            <p style="margin: 5px 0 0 0; color: #94a3b8; font-size: 13px; font-weight: 400;">\n                Premium Developer Analytics\n            </p>\n        </div>\n        <hr style="border: 0; border-top: 1px solid rgba(255,255,255,0.06); margin-bottom: 20px;" />\n        ', unsafe_allow_html=True)
    st.sidebar.markdown('### Profile Fetcher')
    default_user = st.session_state.get('username', 'torvalds')
    default_token = st.session_state.get('token', '')
    username_input = st.sidebar.text_input('GitHub Username / Profile URL', value=default_user, help='Search any public developer profile using username or link')
    username = extract_username(username_input)
    token = st.sidebar.text_input('Personal Access Token', value=default_token, type='password', help='Highly recommended to prevent rate limits and fetch detailed GraphQL data')
    st.session_state['username'] = username
    st.session_state['token'] = token
    st.sidebar.markdown('<br>', unsafe_allow_html=True)
    st.sidebar.markdown('### Analytics Dashboard')
    pages = ['Overview', 'Repositories', 'Contributions', 'Languages', 'Productivity', 'Collaboration', 'Repository Health', 'Predictions', 'Insights', 'Open Source Discovery']
    selected_page = st.sidebar.radio('Navigate', pages, label_visibility='collapsed', key='navigation_radio')
    st.sidebar.markdown('\n        <br><br><br>\n        <div style="padding: 10px; background: rgba(255,255,255,0.02); border-radius: 8px; border: 1px solid rgba(255,255,255,0.04); text-align: center;">\n            <span style="font-size: 11px; color: #64748b;">Enterprise Release v1.0.0</span>\n        </div>\n        ', unsafe_allow_html=True)
    return selected_page