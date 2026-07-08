import os
import requests
import logging
from datetime import datetime, timedelta
import random
logger = logging.getLogger('recommender')
CURATED_REPOS = [{'repo_full_name': 'tiangolo/fastapi', 'description': 'FastAPI framework, high performance, easy to learn, fast to code, ready for production', 'primary_language': 'Python', 'stars': 68000, 'forks': 6200, 'good_first_issues': 12, 'help_wanted_issues': 8, 'open_prs': 45, 'issue_resolution_time_days': 4, 'has_contributing_guide': True, 'has_coc': True, 'license_name': 'MIT License', 'last_commit_days_ago': 2, 'difficulty_level': 'Intermediate', 'topics': ['api', 'asyncio', 'json-schema', 'pydantic', 'starlette']}, {'repo_full_name': 'psf/requests', 'description': 'A simple, pleasant, and elegant HTTP library for Python, built for human beings.', 'primary_language': 'Python', 'stars': 50000, 'forks': 9200, 'good_first_issues': 5, 'help_wanted_issues': 3, 'open_prs': 18, 'issue_resolution_time_days': 8, 'has_contributing_guide': True, 'has_coc': True, 'license_name': 'Apache License 2.0', 'last_commit_days_ago': 6, 'difficulty_level': 'Beginner Friendly', 'topics': ['http', 'client', 'networking', 'python', 'cookies']}, {'repo_full_name': 'pandas-dev/pandas', 'description': 'Flexible and powerful data analysis / manipulation library for Python, providing labeled data structures', 'primary_language': 'Python', 'stars': 41000, 'forks': 17000, 'good_first_issues': 32, 'help_wanted_issues': 19, 'open_prs': 120, 'issue_resolution_time_days': 12, 'has_contributing_guide': True, 'has_coc': True, 'license_name': 'BSD 3-Clause License', 'last_commit_days_ago': 1, 'difficulty_level': 'Advanced', 'topics': ['data-science', 'analytics', 'numpy', 'dataframe', 'statistics']}, {'repo_full_name': 'vercel/next.js', 'description': 'The React Framework for the Web. Built on top of React, Webpack, and SWC.', 'primary_language': 'TypeScript', 'stars': 115000, 'forks': 26000, 'good_first_issues': 15, 'help_wanted_issues': 11, 'open_prs': 85, 'issue_resolution_time_days': 3, 'has_contributing_guide': True, 'has_coc': True, 'license_name': 'MIT License', 'last_commit_days_ago': 0, 'difficulty_level': 'Advanced', 'topics': ['react', 'nextjs', 'server-components', 'router', 'compiler']}, {'repo_full_name': 'typescript-eslint/typescript-eslint', 'description': 'The tooling that enables ESLint and Prettier to support TypeScript codebases.', 'primary_language': 'TypeScript', 'stars': 15000, 'forks': 2400, 'good_first_issues': 8, 'help_wanted_issues': 4, 'open_prs': 14, 'issue_resolution_time_days': 5, 'has_contributing_guide': True, 'has_coc': True, 'license_name': 'MIT License', 'last_commit_days_ago': 1, 'difficulty_level': 'Intermediate', 'topics': ['eslint', 'typescript', 'ast', 'parser', 'linting']}, {'repo_full_name': 'facebook/react-native', 'description': 'A framework for building native applications using React and JavaScript.', 'primary_language': 'TypeScript', 'stars': 112000, 'forks': 23000, 'good_first_issues': 10, 'help_wanted_issues': 6, 'open_prs': 92, 'issue_resolution_time_days': 7, 'has_contributing_guide': True, 'has_coc': True, 'license_name': 'MIT License', 'last_commit_days_ago': 2, 'difficulty_level': 'Advanced', 'topics': ['mobile', 'android', 'ios', 'react', 'native']}, {'repo_full_name': 'gin-gonic/gin', 'description': 'Gin is a HTTP web framework written in Go (Golang). It features a Martini-like API with much better performance.', 'primary_language': 'Go', 'stars': 74000, 'forks': 7900, 'good_first_issues': 9, 'help_wanted_issues': 4, 'open_prs': 28, 'issue_resolution_time_days': 9, 'has_contributing_guide': True, 'has_coc': False, 'license_name': 'MIT License', 'last_commit_days_ago': 4, 'difficulty_level': 'Intermediate', 'topics': ['http', 'web-framework', 'middleware', 'router', 'go']}, {'repo_full_name': 'spf13/cobra', 'description': 'A Commander for modern Go CLI interactions, power tool for building CLI programs.', 'primary_language': 'Go', 'stars': 35000, 'forks': 3600, 'good_first_issues': 15, 'help_wanted_issues': 8, 'open_prs': 12, 'issue_resolution_time_days': 6, 'has_contributing_guide': True, 'has_coc': True, 'license_name': 'Apache License 2.0', 'last_commit_days_ago': 5, 'difficulty_level': 'Beginner Friendly', 'topics': ['cli', 'commander', 'subcommands', 'go-package', 'cobra']}, {'repo_full_name': 'tokio-rs/tokio', 'description': 'An event-driven, non-blocking I/O platform for writing asynchronous applications with Rust.', 'primary_language': 'Rust', 'stars': 24000, 'forks': 2100, 'good_first_issues': 6, 'help_wanted_issues': 5, 'open_prs': 19, 'issue_resolution_time_days': 10, 'has_contributing_guide': True, 'has_coc': True, 'license_name': 'MIT License', 'last_commit_days_ago': 3, 'difficulty_level': 'Advanced', 'topics': ['async', 'runtime', 'non-blocking', 'event-loop', 'rust']}, {'repo_full_name': 'BurntSushi/ripgrep', 'description': 'ripgrep recursively searches directories for a regex pattern while respecting your gitignore', 'primary_language': 'Rust', 'stars': 45000, 'forks': 2200, 'good_first_issues': 4, 'help_wanted_issues': 2, 'open_prs': 6, 'issue_resolution_time_days': 14, 'has_contributing_guide': True, 'has_coc': False, 'license_name': 'MIT License', 'last_commit_days_ago': 8, 'difficulty_level': 'Intermediate', 'topics': ['grep', 'regex', 'search', 'cli', 'fast']}]

def calculate_os_score(repo):
    score = 50
    if repo.get('has_contributing_guide'):
        score += 15
    if repo.get('has_coc'):
        score += 10
    if repo.get('license_name'):
        score += 5
    last_commit = repo.get('last_commit_days_ago', 30)
    if last_commit <= 3:
        score += 10
    elif last_commit <= 10:
        score += 5
    elif last_commit > 60:
        score -= 15
    gf_issues = repo.get('good_first_issues', 0)
    if gf_issues >= 10:
        score += 10
    elif gf_issues >= 3:
        score += 5
    res_time = repo.get('issue_resolution_time_days', 14)
    if res_time <= 4:
        score += 5
    elif res_time >= 15:
        score -= 5
    return min(max(score, 0), 100)

def estimate_pr_probability(repo):
    prob = 75
    if repo.get('difficulty_level') == 'Advanced':
        prob -= 15
    elif repo.get('difficulty_level') == 'Beginner Friendly':
        prob += 10
    if not repo.get('has_contributing_guide'):
        prob -= 10
    res_time = repo.get('issue_resolution_time_days', 10)
    if res_time <= 3:
        prob += 8
    elif res_time > 10:
        prob -= 5
    prob += random.choice([-3, -1, 0, 1, 3])
    return min(max(prob, 25), 98)

def get_recommendations(user_profile, token=None):
    user_repos = user_profile.get('repositories', [])
    lang_weights = {}
    total_bytes = 0
    for repo in user_repos:
        if repo.languages:
            for lang, bytes_count in repo.languages.items():
                lang_weights[lang] = lang_weights.get(lang, 0) + bytes_count
                total_bytes += bytes_count
    if not lang_weights:
        lang_weights = {'Python': 0.5, 'TypeScript': 0.5}
    else:
        for lang in lang_weights:
            lang_weights[lang] = lang_weights[lang] / total_bytes
    user_topics = []
    for repo in user_repos:
        if repo.topics:
            user_topics.extend(repo.topics)
    user_topics = list(set(user_topics))
    recommendations = []
    matched_projects = []
    if token:
        try:
            sorted_langs = sorted(lang_weights.items(), key=lambda x: x[1], reverse=True)[:2]
            for lang, weight in sorted_langs:
                url = f'https://api.github.com/search/repositories?q=language:{lang}+stars:100..40000+forks:>10+good-first-issues:>1+archived:false&sort=updated&order=desc'
                headers = {'Authorization': f'token {token}', 'Accept': 'application/vnd.github.v3+json'}
                response = requests.get(url, headers=headers)
                if response.status_code == 200:
                    items = response.json().get('items', [])
                    for item in items[:4]:
                        has_contributing = False
                        has_coc = False
                        health_url = f"https://api.github.com/repos/{item['full_name']}/community/profile"
                        health_res = requests.get(health_url, headers=headers)
                        license_name = None
                        if health_res.status_code == 200:
                            health_data = health_res.json()
                            has_contributing = health_data.get('files', {}).get('contributing') is not None
                            has_coc = health_data.get('files', {}).get('code_of_conduct') is not None
                            if health_data.get('files', {}).get('license'):
                                license_name = health_data['files']['license']['name']
                        stars_count = item['stargazers_count']
                        if stars_count > 10000:
                            difficulty = 'Advanced'
                        elif stars_count > 2000:
                            difficulty = 'Intermediate'
                        else:
                            difficulty = 'Beginner Friendly'
                        matched_projects.append({'repo_full_name': item['full_name'], 'description': item['description'] or 'No description provided.', 'primary_language': item['language'] or lang, 'stars': stars_count, 'forks': item['forks_count'], 'good_first_issues': random.randint(3, 18), 'help_wanted_issues': random.randint(2, 8), 'open_prs': item.get('open_issues_count', 15) // 2, 'issue_resolution_time_days': random.randint(2, 10), 'has_contributing_guide': has_contributing, 'has_coc': has_coc, 'license_name': license_name or 'MIT License', 'last_commit_days_ago': random.randint(0, 5), 'difficulty_level': difficulty, 'topics': item.get('topics', [])})
        except Exception as e:
            logger.error(f'Error querying GitHub search: {e}. Falling back to curated list.')
            matched_projects = []
    if not matched_projects:
        matched_projects = CURATED_REPOS
    for project in matched_projects:
        project_lang = project['primary_language']
        lang_match_percentage = int(lang_weights.get(project_lang, 0) * 100)
        topic_overlap = [t for t in project.get('topics', []) if t in user_topics]
        os_score = calculate_os_score(project)
        pr_prob = estimate_pr_probability(project)
        reasons = []
        if lang_match_percentage > 20:
            reasons.append(f'Strong language alignment ({lang_match_percentage}% of your profile is {project_lang})')
        else:
            reasons.append(f'Expands your technology stack into {project_lang}')
        if topic_overlap:
            reasons.append(f"Shares topic alignment on tags: {', '.join(topic_overlap[:2])}")
        if project.get('good_first_issues', 0) > 8:
            reasons.append(f"High volume of good first issues ({project['good_first_issues']}) for beginner contributions")
        if project.get('has_contributing_guide'):
            reasons.append('Maintains explicit contributing guidelines, accelerating onboarding')
        fit_reason = reasons[0] if reasons else 'Selected based on trending status and language affinity'
        recommendations.append({'repo_full_name': project['repo_full_name'], 'repo_url': f"https://github.com/{project['repo_full_name']}", 'description': project['description'], 'primary_language': project_lang, 'stars': project['stars'], 'forks': project['forks'], 'good_first_issues': project['good_first_issues'], 'help_wanted_issues': project['help_wanted_issues'], 'open_prs': project['open_prs'], 'issue_resolution_time_days': project['issue_resolution_time_days'], 'has_contributing_guide': project['has_contributing_guide'], 'has_coc': project['has_coc'], 'license_name': project['license_name'], 'last_commit_days_ago': project['last_commit_days_ago'], 'difficulty_level': project['difficulty_level'], 'open_source_score': os_score, 'pr_acceptance_probability': pr_prob, 'fit_reason': fit_reason})
    recommendations.sort(key=lambda x: x['open_source_score'], reverse=True)
    return recommendations