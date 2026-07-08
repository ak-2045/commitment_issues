import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from visualizations.theme import THEME_COLORS

def clean_plotly_layout(fig):
    fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(family='Space Grotesk, sans-serif', color=THEME_COLORS['text']), margin=dict(l=40, r=20, t=40, b=40), legend=dict(bgcolor='rgba(10, 15, 26, 0.7)', bordercolor='rgba(16, 185, 129, 0.1)', borderwidth=1, font=dict(size=11)))
    fig.update_xaxes(gridcolor='rgba(255, 255, 255, 0.04)', zerolinecolor='rgba(255, 255, 255, 0.06)', linecolor='rgba(255, 255, 255, 0.1)')
    fig.update_yaxes(gridcolor='rgba(255, 255, 255, 0.04)', zerolinecolor='rgba(255, 255, 255, 0.06)', linecolor='rgba(255, 255, 255, 0.1)')
    return fig

def plot_language_donut(repos):
    lang_bytes = {}
    for r in repos:
        if r.languages:
            for lang, bytes_count in r.languages.items():
                lang_bytes[lang] = lang_bytes.get(lang, 0) + bytes_count
    if not lang_bytes:
        fig = go.Figure()
        fig.add_annotation(text='No language data available', showarrow=False)
        return clean_plotly_layout(fig)
    df = pd.DataFrame(list(lang_bytes.items()), columns=['Language', 'Bytes'])
    df = df.sort_values('Bytes', ascending=False).head(8)
    fig = px.pie(df, names='Language', values='Bytes', hole=0.6, color_discrete_sequence=['#10b981', '#22c55e', '#00ff87', '#f59e0b', '#eab308', '#059669', '#34d399', '#84cc16'])
    fig.update_traces(textposition='inside', textinfo='percent+label', insidetextfont=dict(color='#ffffff', size=11), marker=dict(line=dict(color=THEME_COLORS['background'], width=2)))
    fig.update_layout(title_text='Language Share (by Bytes)', margin=dict(l=20, r=20, t=50, b=20))
    return clean_plotly_layout(fig)

def plot_commits_timeline_with_ma(contributions):
    commits = [c for c in contributions if c.type == 'commit']
    if not commits:
        fig = go.Figure()
        fig.add_annotation(text='No commit history to plot', showarrow=False)
        return clean_plotly_layout(fig)
    df = pd.DataFrame({'date': [c.created_at.date() for c in commits]})
    df_daily = df.groupby('date').size().reset_index(name='commits')
    r = pd.date_range(start=df_daily['date'].min(), end=datetime.now().date(), freq='D')
    df_daily = df_daily.set_index('date').reindex(r, fill_value=0).reset_index()
    df_daily.rename(columns={'index': 'date'}, inplace=True)
    df_daily['MA_14'] = df_daily['commits'].rolling(window=14, min_periods=1).mean()
    fig = go.Figure()
    fig.add_trace(go.Bar(x=df_daily['date'], y=df_daily['commits'], name='Daily Commits', marker_color='rgba(16, 185, 129, 0.3)', hoverinfo='x+y'))
    fig.add_trace(go.Scatter(x=df_daily['date'], y=df_daily['MA_14'], name='14-Day Moving Average', line=dict(color=THEME_COLORS['accent'], width=2.5, shape='spline'), mode='lines'))
    fig.update_layout(title_text='Daily Commit Activity & Moving Average', hovermode='x unified')
    return clean_plotly_layout(fig)

def plot_weekday_activity(contributions):
    commits = [c for c in contributions if c.type == 'commit']
    if not commits:
        fig = go.Figure()
        fig.add_annotation(text='No commits recorded', showarrow=False)
        return clean_plotly_layout(fig)
    df = pd.DataFrame({'weekday': [c.created_at.strftime('%A') for c in commits]})
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    df_grouped = df.groupby('weekday').size().reindex(day_order, fill_value=0).reset_index(name='commits')
    fig = px.bar(df_grouped, x='weekday', y='commits', color='commits', color_continuous_scale=[[0, 'rgba(16, 185, 129, 0.25)'], [1, THEME_COLORS['primary']]], labels={'commits': 'Total Commits', 'weekday': 'Day of Week'})
    fig.update_layout(title_text='Contribution Distribution by Weekday', coloraxis_showscale=False)
    return clean_plotly_layout(fig)

def plot_hourly_heatmap(contributions):
    commits = [c for c in contributions if c.type == 'commit']
    if not commits:
        fig = go.Figure()
        fig.add_annotation(text='No commits recorded', showarrow=False)
        return clean_plotly_layout(fig)
    df = pd.DataFrame({'weekday': [c.created_at.strftime('%A') for c in commits], 'hour': [c.created_at.hour for c in commits]})
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    grid = pd.DataFrame(0, index=day_order, columns=range(24))
    for _, row in df.iterrows():
        grid.loc[row['weekday'], row['hour']] += 1
    fig = go.Figure(data=go.Heatmap(z=grid.values, x=[f'{h}:00' for h in range(24)], y=grid.index, colorscale=[[0, '#0a0f1d'], [0.2, 'rgba(16, 185, 129, 0.2)'], [0.6, THEME_COLORS['primary']], [1.0, THEME_COLORS['accent']]], showscale=False, hoverongaps=False))
    fig.update_layout(title_text='Hourly Activity Heatmap (24-Hour Clock)', height=220, margin=dict(l=60, r=15, t=45, b=25))
    return clean_plotly_layout(fig)

def plot_repo_bubble(repos):
    if not repos:
        fig = go.Figure()
        fig.add_annotation(text='No repositories to map', showarrow=False)
        return clean_plotly_layout(fig)
    df_list = []
    for r in repos:
        if not r.is_fork:
            total_bytes = sum(r.languages.values()) if r.languages else 0
            df_list.append({'name': r.name, 'stars': r.stars_count, 'forks': r.forks_count, 'language': r.primary_language or 'Unknown', 'bytes': total_bytes, 'size_display': np.clip(total_bytes / 1000, 10, 500)})
    if not df_list:
        fig = go.Figure()
        fig.add_annotation(text='No source repositories', showarrow=False)
        return clean_plotly_layout(fig)
    df = pd.DataFrame(df_list)
    fig = px.scatter(df, x='stars', y='forks', size='size_display', color='language', hover_name='name', labels={'stars': 'Stargazers', 'forks': 'Forks'}, color_discrete_sequence=['#10b981', '#22c55e', '#f59e0b', '#eab308', '#00ff87', '#059669', '#84cc16', '#fef08a'], size_max=40)
    fig.update_layout(title_text='Repository Impact (Stars vs. Forks; Bubble Size = Code Bytes)', hovermode='closest')
    return clean_plotly_layout(fig)

def plot_forecasting_chart(historical_contributions, forecast_results):
    commits = [c for c in historical_contributions if c.type == 'commit']
    if not commits or not forecast_results:
        fig = go.Figure()
        fig.add_annotation(text='Insufficient data for forecasting visualizer', showarrow=False)
        return clean_plotly_layout(fig)
    df = pd.DataFrame({'date': [c.created_at for c in commits]})
    df['week_start'] = df['date'].dt.to_period('W').dt.start_time
    weekly_data = df.groupby('week_start').size().reset_index(name='commits')
    weekly_data = weekly_data.sort_values('week_start')
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=weekly_data['week_start'], y=weekly_data['commits'], name='Historical Weekly Commits', line=dict(color='rgba(255, 255, 255, 0.4)', width=2), mode='lines+markers'))
    f_dates = [item[0] for item in forecast_results]
    f_vals = [item[1] for item in forecast_results]
    f_dates = [weekly_data['week_start'].max()] + f_dates
    f_vals = [weekly_data['commits'].values[-1]] + f_vals
    fig.add_trace(go.Scatter(x=f_dates, y=f_vals, name='ML Predictive Forecast', line=dict(color=THEME_COLORS['accent'], width=2.5, dash='dash'), mode='lines+markers'))
    fig.update_layout(title_text='Developer Productivity Forecast (8-Week Projection)', hovermode='x unified')
    return clean_plotly_layout(fig)

def plot_contribution_heatmap(daily_contributions):
    if not daily_contributions:
        fig = go.Figure()
        fig.add_annotation(text='No contribution history to map', showarrow=False)
        return clean_plotly_layout(fig)
    df = pd.DataFrame(daily_contributions)
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values('date')
    start_date = df['date'].min()
    df['day_of_week'] = df['date'].dt.dayofweek
    df['week_index'] = df['date'].apply(lambda d: (d - start_date).days // 7)
    grid = df.pivot(index='day_of_week', columns='week_index', values='commit_count').fillna(0)
    for i in range(7):
        if i not in grid.index:
            grid.loc[i] = 0.0
    grid = grid.sort_index()
    weekdays = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    grid_labels = [weekdays[i] for i in grid.index]
    green_scale = [[0.0, '#090d16'], [0.2, '#064e3b'], [0.5, '#047857'], [0.8, '#10b981'], [1.0, '#00ff87']]
    fig = go.Figure(data=go.Heatmap(z=grid.values, x=list(range(grid.shape[1])), y=grid_labels, colorscale=green_scale, showscale=False, xgap=2.5, ygap=2.5, hoverongaps=False, hovertemplate='Week %{x}, %{y}<br>Commits: %{z}<extra></extra>'))
    fig.update_layout(height=160, margin=dict(l=40, r=10, t=10, b=20), xaxis=dict(showgrid=False, visible=False, fixedrange=True), yaxis=dict(showgrid=False, categoryorder='array', categoryarray=['Sun', 'Sat', 'Fri', 'Thu', 'Wed', 'Tue', 'Mon'], fixedrange=True))
    return clean_plotly_layout(fig)