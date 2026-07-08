import streamlit as st
import os
import logging
# pyrefly: ignore [missing-import]
from PIL import Image, ImageDraw, ImageOps
from dotenv import load_dotenv

def make_image_circular(image_path):
    try:
        img = Image.open(image_path).convert("RGBA")
        size = img.size
        mask = Image.new('L', size, 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse((0, 0) + size, fill=255)
        img.putalpha(mask)
        return img
    except Exception:
        try:
            return Image.open(image_path)
        except Exception:
            return None

try:
    fav_icon = make_image_circular('commitment_issues_logo.png')
    if fav_icon:
        st.set_page_config(page_title='Commitment Issues - Premium Developer Analytics', page_icon=fav_icon, layout='wide', initial_sidebar_state='collapsed')
    else:
        st.set_page_config(page_title='Commitment Issues - Premium Developer Analytics', layout='wide', initial_sidebar_state='collapsed')
except Exception:
    st.set_page_config(page_title='Commitment Issues - Premium Developer Analytics', layout='wide', initial_sidebar_state='collapsed')

from services.db_service import init_db, save_developer_data, get_developer_profile
from services.github_service import fetch_developer_profile_graphql, generate_demo_data
from analytics.metrics import calculate_developer_metrics
from visualizations.theme import inject_custom_theme
from views import render_overview, render_repositories, render_contributions, render_languages, render_productivity, render_collaboration, render_health, render_predictions, render_insights, render_open_source

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('app')
init_db()
inject_custom_theme()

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

import base64
def get_base64_image(image_path):
    try:
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode()
    except Exception:
        return ""

logo_base64 = get_base64_image('commitment_issues_logo.png')
if logo_base64:
    brand_html = f'''
    <div style="display: flex; align-items: center; justify-content: flex-start; gap: 24px; margin-top: 18px; margin-bottom: 32px; flex-wrap: wrap; position: relative; z-index: 1;">
        <div style="position: relative; width: 72px; height: 72px; display: flex; align-items: center; justify-content: center; flex-shrink: 0;">
            <div style="position: absolute; inset: -8px; border-radius: 50%; border: 1px dashed rgba(16, 185, 129, 0.35); animation: orbitSpin 18s linear infinite;"></div>
            <div style="position: absolute; inset: -2px; border-radius: 50%; animation: ringPulse 2.6s ease-in-out infinite;"></div>
            <img src="data:image/png;base64,{logo_base64}" style="height: 62px; width: 62px; border-radius: 50%; object-fit: cover; border: 2px solid rgba(16, 185, 129, 0.55); filter: drop-shadow(0 0 14px rgba(16, 185, 129, 0.45)); position: relative; z-index: 2;" />
        </div>
        <div style="text-align: left; display: inline-block; vertical-align: middle;">
            <h1 class="glow-title" style="margin: 0; font-size: 44px; font-weight: 700; line-height: 1.02; letter-spacing: -0.02em; font-family: 'Space Grotesk', sans-serif;"><span class="gradient-text">Commitment Issues</span></h1>
            <p style="margin: 8px 0 0 0; color: #8fa3ad; font-size: 13px; font-weight: 500; font-family: 'JetBrains Mono', monospace; text-transform: uppercase; letter-spacing: 0.14em; display: flex; align-items: center; gap: 8px;"><span style="width: 6px; height: 6px; border-radius: 50%; background: #10b981; box-shadow: 0 0 8px rgba(16,185,129,0.8); display: inline-block;"></span>A fun github activity tracker</p>
        </div>
    </div>
    '''
    st.markdown(brand_html, unsafe_allow_html=True)
else:
    st.markdown('''
    <div style="text-align: left; margin-top: 18px; margin-bottom: 32px; position: relative; z-index: 1;">
        <h1 class="glow-title" style="margin: 0; font-size: 46px; font-weight: 700; letter-spacing: -0.02em; font-family: 'Space Grotesk', sans-serif;"><span class="gradient-text">Commitment Issues</span></h1>
        <p style="margin: 8px 0 0 0; color: #8fa3ad; font-size: 13px; font-weight: 500; font-family: 'JetBrains Mono', monospace; text-transform: uppercase; letter-spacing: 0.14em; display: flex; align-items: center; gap: 8px;"><span style="width: 6px; height: 6px; border-radius: 50%; background: #10b981; box-shadow: 0 0 8px rgba(16,185,129,0.8); display: inline-block;"></span>A fun github activity tracker</p>
    </div>
    ''', unsafe_allow_html=True)
default_user = st.session_state.get('username', 'torvalds')
default_token = st.session_state.get('token', '')
has_profile = 'profile' in st.session_state
with st.expander('Connection Settings', expanded=not has_profile):
    col1, col2 = st.columns([1, 1])
    with col1:
        username_input = st.text_input('GitHub Username / Profile URL', value=default_user, help='Enter a GitHub username or paste a full profile link')
        username = extract_username(username_input)
    with col2:
        token_input = st.text_input('Personal Access Token', value=default_token, type='password', help='Highly recommended to prevent rate limits and fetch detailed GraphQL data')
    col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 1])
    with col_btn2:
        fetch_clicked = st.button('Fetch Developer Profile', width='stretch')
    if fetch_clicked:
        st.session_state['username'] = username
        st.session_state['token'] = token_input
        if 'profile' in st.session_state:
            del st.session_state['profile']
        st.rerun()
st.markdown('<br>', unsafe_allow_html=True)
pages = ['Overview', 'Repositories', 'Contributions', 'Languages', 'Productivity', 'Collaboration', 'Repository Health', 'Predictions', 'Insights', 'Open Source Discovery']
selected_page = st.segmented_control('Menu Navigation', pages, default='Overview', label_visibility='collapsed', key='nav_bar_segmented')
st.markdown('<br><br>', unsafe_allow_html=True)
username = st.session_state.get('username', 'torvalds')
token = st.session_state.get('token') or os.getenv('GITHUB_TOKEN')
profile_needed = 'profile' not in st.session_state or st.session_state.get('loaded_username') != username
if profile_needed:
    profile = get_developer_profile(username)
    if profile and username.lower() == 'torvalds' and not any(r.name == 'linux' for r in profile['repositories']):
        profile = None
    if profile:
        logger.info(f'Loaded {username} profile directly from database.')
        st.session_state['profile'] = profile
        st.session_state['scores'] = calculate_developer_metrics(profile)
        st.session_state['loaded_username'] = username
        st.rerun()
    elif token:
        try:
            with st.spinner(f'Querying GitHub GraphQL API for @{username}...'):
                user_dict, repos_list, contributions_list, daily_commits = fetch_developer_profile_graphql(username, token)
                save_developer_data(user_dict, repos_list, contributions_list, daily_commits)
                profile = get_developer_profile(username)
                st.session_state['profile'] = profile
                st.session_state['scores'] = calculate_developer_metrics(profile)
                st.session_state['loaded_username'] = username
                st.toast(f'Successfully fetched and cached @{username}!', icon='ℹ️')
                st.rerun()
        except Exception as e:
            st.error(f'Failed to fetch profile: {e}')
            st.info('Loading sandbox demo profile instead...')
            user_dict, repos_list, contributions_list, daily_commits = generate_demo_data(username)
            save_developer_data(user_dict, repos_list, contributions_list, daily_commits)
            profile = get_developer_profile(username)
            st.session_state['profile'] = profile
            st.session_state['scores'] = calculate_developer_metrics(profile)
            st.session_state['loaded_username'] = username
            st.rerun()
    else:
        with st.spinner(f'Generating sandbox demo profile for @{username}...'):
            user_dict, repos_list, contributions_list, daily_commits = generate_demo_data(username)
            save_developer_data(user_dict, repos_list, contributions_list, daily_commits)
            profile = get_developer_profile(username)
            st.session_state['profile'] = profile
            st.session_state['scores'] = calculate_developer_metrics(profile)
            st.session_state['loaded_username'] = username
            st.rerun()
if st.session_state.get('profile'):
    profile = st.session_state['profile']
    scores = st.session_state['scores']
    if selected_page == 'Overview':
        render_overview(profile, scores)
    elif selected_page == 'Repositories':
        render_repositories(profile)
    elif selected_page == 'Contributions':
        render_contributions(profile)
    elif selected_page == 'Languages':
        render_languages(profile)
    elif selected_page == 'Productivity':
        render_productivity(profile, scores)
    elif selected_page == 'Collaboration':
        render_collaboration(profile)
    elif selected_page == 'Repository Health':
        render_health(profile)
    elif selected_page == 'Predictions':
        render_predictions(profile)
    elif selected_page == 'Insights':
        render_insights(profile, scores)
    elif selected_page == 'Open Source Discovery':
        render_open_source(profile)
else:
    st.markdown('''
    <div style="text-align: center; margin-top: 100px;">
        <h2 style="font-size: 32px; font-weight: 700;">No Profile Loaded</h2>
        <p style="color: #8fa3ad; font-size: 16px;">
            Enter a username and token in the Connection Settings panel above, or activate the sandbox mode.
        </p>
    </div>
    ''', unsafe_allow_html=True)