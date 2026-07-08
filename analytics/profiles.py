from datetime import datetime, timedelta
import pandas as pd
import numpy as np

def generate_developer_insights(profile, scores):
    user = profile['user']
    repos = profile['repositories']
    contributions = profile['contributions']
    daily_commits = profile['daily_contributions']
    insights = []
    commits = [c for c in contributions if c.type == 'commit']
    prs = [c for c in contributions if c.type == 'pull_request']
    issues = [c for c in contributions if c.type == 'issue']
    total_commits_count = len(commits)
    total_prs_count = len(prs)
    total_issues_count = len(issues)
    total_repos_count = len(repos)
    early_commits = 0
    night_commits = 0
    workday_commits = 0
    for c in commits:
        hour = c.created_at.hour
        if 5 <= hour < 9:
            early_commits += 1
        elif hour >= 22 or hour < 4:
            night_commits += 1
        if 9 <= hour < 17:
            workday_commits += 1
    early_ratio = early_commits / total_commits_count if total_commits_count > 0 else 0
    night_ratio = night_commits / total_commits_count if total_commits_count > 0 else 0
    workday_ratio = workday_commits / total_commits_count if total_commits_count > 0 else 0
    if night_ratio > 0.25:
        insights.append({'title': 'Night Owl Coding Habit', 'description': f'A significant portion of your commits ({int(night_ratio * 100)}%) occur between 10 PM and 4 AM. You tend to do your best deep-work coding in the quiet late hours.', 'category': 'info', 'value': f'{int(night_ratio * 100)}% late commits'})
    else:
        insights.append({'title': 'Standard Working Hours Alignment', 'description': 'Your commit timeline shows you mostly code during standard business hours. You maintain a structured daily developer cycle.', 'category': 'info', 'value': f'{int(workday_ratio * 100)}% workday commits'})
    if early_ratio > 0.15:
        insights.append({'title': 'Early Bird Commits', 'description': f'You show high productivity in the early morning ({int(early_ratio * 100)}% of commits before 9 AM). You start your developer routine ahead of the curve.', 'category': 'positive', 'value': f'{int(early_ratio * 100)}% morning commits'})
    weekend_commits = len([c for c in commits if c.created_at.weekday() >= 5])
    weekend_ratio = weekend_commits / total_commits_count if total_commits_count > 0 else 0
    if weekend_ratio > 0.25:
        insights.append({'title': 'Weekend Warrior', 'description': f'Over {int(weekend_ratio * 100)}% of your development contributions happen on Saturdays and Sundays, suggesting you dedicate personal time to projects or hobby building.', 'category': 'info', 'value': f'{int(weekend_ratio * 100)}% weekend commits'})
    elif weekend_ratio < 0.05:
        insights.append({'title': 'Weekend Rest Discipline', 'description': 'You maintain a strict boundary between workdays and weekends, committing less than 5% on Saturdays and Sundays. This is excellent for long-term coding health.', 'category': 'positive', 'value': 'Healthy boundaries'})
    avg_readme_size = np.mean([r.readme_size for r in repos]) if repos else 0
    repos_with_licenses = len([r for r in repos if r.has_license])
    license_ratio = repos_with_licenses / total_repos_count if total_repos_count > 0 else 0
    if avg_readme_size > 3000:
        insights.append({'title': 'Documentation Excellence', 'description': f'Your repositories boast an average README size of {int(avg_readme_size)} bytes. This indicates a strong focus on explaining code, API references, and user onboarding.', 'category': 'positive', 'value': f'~{int(avg_readme_size / 1024)} KB avg README'})
    elif avg_readme_size < 500 and total_repos_count > 0:
        insights.append({'title': 'Documentation Deficit', 'description': 'Your repositories have minimal documentation, averaging less than 500 bytes per README. Expanding instructions will make your projects much more accessible to contributors.', 'category': 'warning', 'value': f'{int(avg_readme_size)} bytes avg README'})
    if license_ratio > 0.8 and total_repos_count > 0:
        insights.append({'title': 'Compliance Standardizer', 'description': f'With {int(license_ratio * 100)}% of your repositories containing license headers, your projects are officially open-source ready, ensuring legal clarity for forkers.', 'category': 'positive', 'value': f'{int(license_ratio * 100)}% licensed'})
    elif license_ratio < 0.2 and total_repos_count > 0:
        insights.append({'title': 'Licensing Neglect', 'description': 'Fewer than 20% of your repositories have open-source licenses. Adding standard licenses (like MIT or Apache 2.0) is crucial for clarity on distribution rights.', 'category': 'warning', 'value': f'{int(license_ratio * 100)}% licensed'})
    df_daily = pd.DataFrame(daily_commits)
    burst_days = len(df_daily[df_daily['commit_count'] >= 8]) if not df_daily.empty else 0
    if burst_days >= 3:
        insights.append({'title': 'High-Intensity Sprints', 'description': f'Detected {burst_days} high-activity sprint days with 8 or more commits in 24 hours. You occasionally enter deep execution flows to ship whole features rapidly.', 'category': 'positive', 'value': f'{burst_days} sprint days'})
    lang_bytes = {}
    for r in repos:
        if r.languages:
            for lang, bytes_count in r.languages.items():
                lang_bytes[lang] = lang_bytes.get(lang, 0) + bytes_count
    primary_lang = None
    primary_ratio = 0
    if lang_bytes:
        total_bytes = sum(lang_bytes.values())
        sorted_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)
        primary_lang = sorted_langs[0][0]
        primary_ratio = sorted_langs[0][1] / total_bytes
    if primary_lang and primary_ratio > 0.65:
        insights.append({'title': f'{primary_lang} Specialist', 'description': f'Your codebase is heavily centered around {primary_lang} ({int(primary_ratio * 100)}% of all lines of code). You are highly specialized in this tech ecosystem.', 'category': 'positive', 'value': f'{int(primary_ratio * 100)}% {primary_lang}'})
    elif primary_lang and len(lang_bytes) >= 4:
        insights.append({'title': 'Polyglot Developer', 'description': f'You show high language diversity, maintaining code across {len(lang_bytes)} distinct languages. Your primary tech stack is {primary_lang}, but you are highly adaptable.', 'category': 'positive', 'value': f'{len(lang_bytes)} languages'})
    pr_ratio = total_prs_count / (total_commits_count + total_prs_count + total_issues_count) if total_commits_count + total_prs_count + total_issues_count > 0 else 0
    if pr_ratio > 0.15:
        insights.append({'title': 'Collaborative Integration Focus', 'description': f'A notable portion of your contributions ({int(pr_ratio * 100)}%) are Pull Requests. You focus heavily on code reviews, cooperative codebases, and code quality controls.', 'category': 'positive', 'value': f'{int(pr_ratio * 100)}% PR contributions'})
    else:
        insights.append({'title': 'Independent Builder Mode', 'description': 'Your activity is heavily weighted toward direct commits rather than Pull Requests. You mostly build independently in your own branch architectures.', 'category': 'info', 'value': 'Direct-push centric'})
    df_daily_sorted = df_daily.sort_values('date') if not df_daily.empty else pd.DataFrame()
    gaps = []
    if not df_daily_sorted.empty:
        active_dates = df_daily_sorted[df_daily_sorted['commit_count'] > 0]['date'].tolist()
        if len(active_dates) > 1:
            for d in range(1, len(active_dates)):
                gap = (active_dates[d] - active_dates[d - 1]).days
                if gap > 1:
                    gaps.append(gap)
    max_gap = max(gaps) if gaps else 0
    if max_gap > 35:
        insights.append({'title': 'Repository Inactivity Gap', 'description': f'There was an inactive gap of {max_gap} days with no commit activity in the past year. This could signify a career pivot, vacation, or shift to a private code repository.', 'category': 'warning', 'value': f'{max_gap} days gap'})
    total_stars = sum((r.stars_count for r in repos))
    forks_count = sum((r.forks_count for r in repos))
    if total_stars > 100:
        insights.append({'title': 'Community Attraction', 'description': f'Your open-source projects have accumulated {total_stars} stars. Your work resonates with developer communities, showcasing good technical utility.', 'category': 'positive', 'value': f'{total_stars} total stars'})
    if forks_count > 25:
        insights.append({'title': 'High Adaptability (Fork Magnet)', 'description': f'Your code has been forked {forks_count} times, indicating that other developers are reading, adapting, and building upon your foundations.', 'category': 'positive', 'value': f'{forks_count} total forks'})
    total_open_issues = sum((r.open_issues_count for r in repos))
    if total_open_issues > 15:
        insights.append({'title': 'Maintenance Debt Risk', 'description': f'There are currently {total_open_issues} open issues across your repositories. Setting aside time to triage, close, or label these issues will clean your profiles.', 'category': 'warning', 'value': f'{total_open_issues} open issues'})
    elif total_repos_count > 5:
        insights.append({'title': 'Tidy Repository Hygiene', 'description': f'You maintain highly responsive codebases. Across {total_repos_count} repositories, you have only {total_open_issues} open issues. Excellent maintenance hygiene.', 'category': 'positive', 'value': 'Zero/Low issue backlog'})
    last_60_days = datetime.now() - timedelta(days=60)
    recent_repos = len(set([c.repo_name for c in commits if c.created_at >= last_60_days]))
    if recent_repos >= 4:
        insights.append({'title': 'Active Context Switcher', 'description': f'You made commits to {recent_repos} distinct repositories in the last 60 days. You are comfortable multi-tasking across different modules and architectures.', 'category': 'info', 'value': f'{recent_repos} active repos'})
    elif recent_repos == 1:
        insights.append({'title': 'Deep Focus Mode', 'description': 'You have focused your commits entirely on a single repository over the last 60 days. This single-minded focus allows for deep, undisturbed code execution.', 'category': 'positive', 'value': 'Focused shipping'})
    lines_added = sum((c.lines_added for c in contributions if c.type == 'commit' and c.lines_added is not None))
    lines_deleted = sum((c.lines_deleted for c in contributions if c.type == 'commit' and c.lines_deleted is not None))
    churn_ratio = lines_deleted / lines_added if lines_added > 0 else 0
    if churn_ratio > 0.5:
        insights.append({'title': 'Aggressive Refactoring Habit', 'description': f'For every 10 lines of code you add, you delete {int(churn_ratio * 10)} lines. You actively prune code debt and optimize files instead of just stacking lines.', 'category': 'positive', 'value': f'{int(churn_ratio * 100)}% refactor ratio'})
    if scores['consistency_score'] >= 60:
        insights.append({'title': 'Highly Consistent Contribution Rhythm', 'description': 'You maintain a steady contribution rhythm, avoiding long periods of dormancy. This habit builds trust with open-source project collaborators.', 'category': 'positive', 'value': f"Consistency: {scores['consistency_score']}/100"})
    else:
        insights.append({'title': 'Bursty Developer Profile', 'description': 'Your contributions arrive in sudden bursts separated by longer periods of inactivity. This represents a project-oriented or sprint-based workflow.', 'category': 'info', 'value': f"Consistency: {scores['consistency_score']}/100"})
    if scores['developer_rank'] in ['S Tier', 'A Tier']:
        insights.append({'title': 'Elite Developer Profile', 'description': f"Your overall metrics qualify you as a {scores['developer_rank']} contributor. This ranks you among the top tier of GitHub development activity.", 'category': 'positive', 'value': scores['developer_rank']})
    forked_repos = len([r for r in repos if r.is_fork])
    if forked_repos > 0:
        insights.append({'title': 'Open Source Ecosystem Citizen', 'description': f'You have forked {forked_repos} repositories. You actively copy and test upstream repositories to learn, debug, or write PRs.', 'category': 'positive', 'value': f'{forked_repos} forks loaded'})
    repos_with_topics = len([r for r in repos if r.topics and len(r.topics) > 0])
    if repos_with_topics > 0:
        insights.append({'title': 'Structured Metadata Habits', 'description': f'You tag topics in {repos_with_topics} of your repositories. This aids search optimization and makes your repositories easier to discover on GitHub.', 'category': 'positive', 'value': f'{repos_with_topics} repos tagged'})
    if scores['burnout_score'] > 60:
        insights.append({'title': 'Elevated Burnout Risk', 'description': f"Your high burnout score ({scores['burnout_score']}/100) indicates intense midnight coding and weekend sprints. Consider introducing coding rest periods.", 'category': 'warning', 'value': f"Risk: {scores['burnout_score']}/100"})
    else:
        insights.append({'title': 'Sustainable Work-Life Balance', 'description': f"Your burnout score is low ({scores['burnout_score']}/100). You manage a coding routine that minimizes fatigue and maintains developers sanity.", 'category': 'positive', 'value': 'Low fatigue risk'})
    if user.followers and user.following:
        ratio = user.followers / user.following
        if ratio > 2.0:
            insights.append({'title': 'Influential Developer Footprint', 'description': f'You have a follower-to-following ratio of {ratio:.1f}. You attract followers based on the quality of your profile, projects, and work.', 'category': 'positive', 'value': f'{ratio:.1f}x follower ratio'})
    if total_repos_count > 0:
        stars_per_repo = total_stars / total_repos_count
        if stars_per_repo > 5.0:
            insights.append({'title': 'High Impact Projects', 'description': f'Your repositories average {stars_per_repo:.1f} stars each, suggesting high impact and build quality per repository shipped.', 'category': 'positive', 'value': f'{stars_per_repo:.1f} stars/repo'})
    one_year_ago = datetime.now() - timedelta(days=365)
    abandoned_repos = len([r for r in repos if r.pushed_at and r.pushed_at < one_year_ago])
    if abandoned_repos > 0:
        insights.append({'title': 'Stale Projects Detected', 'description': f"Found {abandoned_repos} repositories that haven't received a commit in over a year. Archiving these repositories clarifies your active portfolio.", 'category': 'warning', 'value': f'{abandoned_repos} stale projects'})
    return insights[:22]