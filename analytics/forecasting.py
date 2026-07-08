from datetime import datetime, timedelta
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression

def forecast_weekly_commits(contributions, weeks_to_forecast=8):
    commit_contributions = [c for c in contributions if c.type == 'commit']
    if len(commit_contributions) < 10:
        forecast_dates = [datetime.now() + timedelta(weeks=i) for i in range(1, weeks_to_forecast + 1)]
        forecast_values = [max(1, len(commit_contributions) // 12)] * weeks_to_forecast
        return (list(zip(forecast_dates, forecast_values)), 0.0)
    df = pd.DataFrame({'date': [c.created_at for c in commit_contributions]})
    df['week_start'] = df['date'].dt.to_period('W').dt.start_time
    weekly_data = df.groupby('week_start').size().reset_index(name='commit_count')
    weekly_data = weekly_data.sort_values('week_start')
    all_weeks = pd.date_range(start=weekly_data['week_start'].min(), end=datetime.now(), freq='W')
    weekly_data = weekly_data.set_index('week_start').reindex(all_weeks, fill_value=0).reset_index()
    weekly_data.rename(columns={'index': 'week_start'}, inplace=True)
    X = np.arange(len(weekly_data)).reshape(-1, 1)
    y = weekly_data['commit_count'].values
    model = LinearRegression()
    model.fit(X, y)
    future_X = np.arange(len(weekly_data), len(weekly_data) + weeks_to_forecast).reshape(-1, 1)
    predictions = model.predict(future_X)
    predictions = np.clip(predictions, 0, None)
    forecast_dates = [weekly_data['week_start'].max() + timedelta(weeks=i) for i in range(1, weeks_to_forecast + 1)]
    forecast_results = list(zip(forecast_dates, [round(p, 1) for p in predictions]))
    trend_slope = float(model.coef_[0])
    return (forecast_results, trend_slope)

def forecast_repository_growth(repos, months_to_forecast=6):
    if not repos:
        return ([], [], 0.0)
    repo_data = []
    for r in repos:
        if r.created_at:
            repo_data.append({'created_at': r.created_at, 'stars': r.stars_count, 'forks': r.forks_count})
    if not repo_data:
        return ([], [], 0.0)
    df = pd.DataFrame(repo_data)
    df = df.sort_values('created_at')
    df['cumulative_stars'] = df['stars'].cumsum()
    df['cumulative_forks'] = df['forks'].cumsum()
    first_date = df['created_at'].min()
    df['days_elapsed'] = (df['created_at'] - first_date).dt.days
    X = df['days_elapsed'].values.reshape(-1, 1)
    y_stars = df['cumulative_stars'].values
    if len(df) < 3:
        future_dates = [datetime.now() + timedelta(days=i * 30) for i in range(1, months_to_forecast + 1)]
        star_val = int(df['cumulative_stars'].max())
        fork_val = int(df['cumulative_forks'].max())
        return (future_dates, [star_val] * months_to_forecast, 0.0)
    model_stars = LinearRegression()
    model_stars.fit(X, y_stars)
    future_days = np.array([df['days_elapsed'].max() + i * 30 for i in range(1, months_to_forecast + 1)]).reshape(-1, 1)
    star_predictions = model_stars.predict(future_days)
    star_predictions = np.clip(star_predictions, df['cumulative_stars'].max(), None)
    future_dates = [datetime.now() + timedelta(days=i * 30) for i in range(1, months_to_forecast + 1)]
    star_growth_slope = float(model_stars.coef_[0] * 30)
    return (future_dates, [int(s) for s in star_predictions], star_growth_slope)