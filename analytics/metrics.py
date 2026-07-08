import math
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

def calculate_developer_metrics(profile):
    user = profile['user']
    repos = profile['repositories']
    contributions = profile['contributions']
    daily_commits = profile['daily_contributions']
    total_commits = len([c for c in contributions if c.type == 'commit'])
    total_prs = len([c for c in contributions if c.type == 'pull_request'])
    total_issues = len([c for c in contributions if c.type == 'issue'])
    raw_activity = total_commits + total_prs * 4.0 + total_issues * 2.0
    activity_score = 0
    if raw_activity > 0:
        activity_score = int(min(100, 100 * math.log10(raw_activity + 1) / 3.0))
    commit_dates = [c.created_at.date() for c in contributions if c.type == 'commit']
    consistency_score = 0
    if commit_dates:
        df_commits = pd.DataFrame({'date': commit_dates})
        df_commits['date'] = pd.to_datetime(df_commits['date'])
        df_commits['week'] = df_commits['date'].dt.to_period('W')
        weekly_counts = df_commits.groupby('week').size()
        all_weeks = pd.period_range(start=datetime.now() - timedelta(weeks=52), end=datetime.now(), freq='W')
        weekly_counts = weekly_counts.reindex(all_weeks, fill_value=0)
        mean_commits = weekly_counts.mean()
        std_commits = weekly_counts.std()
        if mean_commits > 0:
            coef_variation = std_commits / mean_commits
            consistency_score = int(max(0, 100 * (1 - coef_variation / 2.5)))
        else:
            consistency_score = 0
    if activity_score >= 80 and consistency_score >= 70:
        dev_rank = 'S Tier'
    elif activity_score >= 65 and consistency_score >= 50:
        dev_rank = 'A Tier'
    elif activity_score >= 45 and consistency_score >= 35:
        dev_rank = 'B Tier'
    elif activity_score >= 20 and consistency_score >= 15:
        dev_rank = 'C Tier'
    else:
        dev_rank = 'D Tier'
    lang_bytes = {}
    for r in repos:
        if r.languages:
            for lang, bytes_count in r.languages.items():
                lang_bytes[lang] = lang_bytes.get(lang, 0) + bytes_count
    lang_diversity_score = 0
    if lang_bytes:
        total_bytes = sum(lang_bytes.values())
        probs = [count / total_bytes for count in lang_bytes.values()]
        entropy = -sum((p * math.log2(p) for p in probs if p > 0))
        max_entropy = math.log2(6)
        lang_diversity_score = int(min(100, 100 * (entropy / max_entropy)))
    night_commits_count = 0
    weekend_commits_count = 0
    consecutive_days_active = 0
    commit_contributions = [c for c in contributions if c.type == 'commit']
    for c in commit_contributions:
        if c.created_at.hour >= 22 or c.created_at.hour <= 4:
            night_commits_count += 1
        if c.created_at.weekday() >= 5:
            weekend_commits_count += 1
    night_ratio = night_commits_count / len(commit_contributions) if commit_contributions else 0
    weekend_ratio = weekend_commits_count / len(commit_contributions) if commit_contributions else 0
    daily_commits_sorted = sorted(daily_commits, key=lambda x: x['date'])
    max_consec = 0
    current_consec = 0
    for day in daily_commits_sorted:
        if day['commit_count'] > 0:
            current_consec += 1
            max_consec = max(max_consec, current_consec)
        else:
            current_consec = 0
    burnout_points = 0
    burnout_points += int(night_ratio * 40)
    burnout_points += int(weekend_ratio * 30)
    if max_consec >= 14:
        burnout_points += 30
    elif max_consec >= 7:
        burnout_points += 15
    elif max_consec >= 4:
        burnout_points += 5
    burnout_score = min(100, burnout_points)
    total_stars = sum((r.stars_count for r in repos))
    followers = user.followers or 0
    raw_popularity = total_stars + followers * 1.5
    popularity_score = int(min(100, 100 * math.log10(raw_popularity + 1) / 4.0)) if raw_popularity > 0 else 0
    longest_streak = max_consec
    current_streak = 0
    for day in reversed(daily_commits_sorted):
        if day['commit_count'] > 0:
            current_streak += 1
        else:
            break
    return {'activity_score': activity_score, 'consistency_score': consistency_score, 'developer_rank': dev_rank, 'lang_diversity_score': lang_diversity_score, 'burnout_score': burnout_score, 'popularity_score': popularity_score, 'longest_streak': longest_streak, 'current_streak': current_streak, 'total_commits': total_commits, 'total_prs': total_prs, 'total_issues': total_issues, 'total_stars': total_stars}

def calculate_repo_metrics(repo):
    quality_points = 0
    if repo.readme_size > 5000:
        quality_points += 25
    elif repo.readme_size > 1000:
        quality_points += 15
    elif repo.readme_size > 0:
        quality_points += 5
    if repo.topics and len(repo.topics) >= 3:
        quality_points += 15
    elif repo.topics and len(repo.topics) > 0:
        quality_points += 5
    if repo.has_license:
        quality_points += 20
    if repo.description and len(repo.description) > 30:
        quality_points += 15
    elif repo.description:
        quality_points += 5
    total_social = repo.stars_count + repo.forks_count
    if total_social > 0:
        issue_ratio = repo.open_issues_count / total_social
        if issue_ratio < 0.15:
            quality_points += 25
        elif issue_ratio < 0.4:
            quality_points += 15
        else:
            quality_points += 5
    else:
        quality_points += 25
    quality_index = min(100, quality_points)
    maintenance_points = 0
    if repo.pushed_at:
        days_since_push = (datetime.now() - repo.pushed_at).days
        if days_since_push <= 7:
            maintenance_points += 40
        elif days_since_push <= 30:
            maintenance_points += 30
        elif days_since_push <= 90:
            maintenance_points += 20
        elif days_since_push <= 365:
            maintenance_points += 10
    if repo.open_issues_count <= 2:
        maintenance_points += 40
    elif repo.open_issues_count <= 10:
        maintenance_points += 25
    else:
        maintenance_points += 10
    if repo.forks_count > 5:
        maintenance_points += 20
    else:
        maintenance_points += 10
    maintenance_score = min(100, maintenance_points)
    community_raw = repo.stars_count + repo.forks_count * 2 + repo.watchers_count * 0.5
    community_score = int(min(100, 20 * math.log2(community_raw + 1))) if community_raw > 0 else 0
    if repo.is_fork:
        bus_factor = 'Multi-maintainer (Upstream)'
    elif repo.stars_count < 10:
        bus_factor = 1
    else:
        bus_factor = max(1, int(math.log10(repo.stars_count + 1) + repo.forks_count * 0.05))
        if bus_factor > 5:
            bus_factor = 5
    stability_score = 100
    if repo.open_issues_count > 0:
        penalty = int(repo.open_issues_count * 3)
        stability_score = max(20, 100 - penalty)
    return {'quality_index': quality_index, 'maintenance_score': maintenance_score, 'community_score': community_score, 'bus_factor': bus_factor, 'stability_score': stability_score}