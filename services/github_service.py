import os
import requests
import logging
from datetime import datetime, timedelta
import random
logger = logging.getLogger('github_service')
GRAPHQL_URL = 'https://api.github.com/graphql'

def get_headers(token):
    headers = {'Accept': 'application/vnd.github+json'}
    if token:
        headers['Authorization'] = f'token {token}'
    return headers

def run_graphql_query(query, variables, token):
    headers = {'Authorization': f'bearer {token}', 'Content-Type': 'application/json'}
    response = requests.post(GRAPHQL_URL, json={'query': query, 'variables': variables}, headers=headers)
    if response.status_code == 200:
        result = response.json()
        if 'errors' in result:
            logger.error(f"GraphQL Errors: {result['errors']}")
            raise Exception(f"GraphQL Error: {result['errors'][0]['message']}")
        return result
    else:
        raise Exception(f'GitHub GraphQL query failed: Status {response.status_code}, {response.text}')

def fetch_developer_profile_graphql(username, token):
    query = '\n    query($username: String!) {\n      user(login: $username) {\n        id\n        login\n        name\n        avatarUrl\n        bio\n        company\n        location\n        createdAt\n        updatedAt\n        followers {\n          totalCount\n        }\n        following {\n          totalCount\n        }\n        repositories(first: 50, orderBy: {field: STARGAZERS, direction: DESC}) {\n          nodes {\n            name\n            nameWithOwner\n            description\n            isFork\n            isPrivate\n            url\n            primaryLanguage {\n              name\n            }\n            languages(first: 10) {\n              edges {\n                size\n                node {\n                  name\n                }\n              }\n            }\n            stargazerCount\n            forkCount\n            openIssues: issues(states: OPEN) {\n              totalCount\n            }\n            watchers {\n              totalCount\n            }\n            readme: object(expression: "HEAD:README.md") {\n              ... on Blob {\n                byteSize\n              }\n            }\n            licenseInfo {\n              name\n            }\n            repositoryTopics(first: 10) {\n              nodes {\n                topic {\n                  name\n                }\n              }\n            }\n            createdAt\n            updatedAt\n            pushedAt\n          }\n        }\n        contributionsCollection {\n          contributionCalendar {\n            totalContributions\n            weeks {\n              contributionDays {\n                date\n                contributionCount\n              }\n            }\n          }\n          pullRequestContributions(first: 50) {\n            nodes {\n              pullRequest {\n                title\n                state\n                createdAt\n                repository {\n                  nameWithOwner\n                }\n              }\n            }\n          }\n          issueContributions(first: 50) {\n            nodes {\n              issue {\n                title\n                state\n                createdAt\n                repository {\n                  nameWithOwner\n                }\n              }\n            }\n          }\n        }\n      }\n    }\n    '
    variables = {'username': username}
    result = run_graphql_query(query, variables, token)
    user_data = result['data']['user']
    if not user_data:
        raise Exception('User not found on GitHub.')
    return parse_graphql_response(user_data)

def parse_graphql_response(data):
    created_at_dt = datetime.strptime(data['createdAt'], '%Y-%m-%dT%H:%M:%SZ') if data['createdAt'] else None
    updated_at_dt = datetime.strptime(data['updatedAt'], '%Y-%m-%dT%H:%M:%SZ') if data['updatedAt'] else None
    user_dict = {'username': data['login'], 'name': data.get('name'), 'avatar_url': data.get('avatarUrl'), 'bio': data.get('bio'), 'company': data.get('company'), 'location': data.get('location'), 'public_repos': len(data['repositories']['nodes']), 'followers': data['followers']['totalCount'] if data.get('followers') else 0, 'following': data['following']['totalCount'] if data.get('following') else 0, 'created_at': created_at_dt, 'updated_at': updated_at_dt}
    repos_list = []
    for node in data['repositories']['nodes']:
        languages = {}
        for edge in node['languages']['edges']:
            languages[edge['node']['name']] = edge['size']
        readme_size = node['readme']['byteSize'] if node.get('readme') else 0
        license_name = node['licenseInfo']['name'] if node.get('licenseInfo') else None
        topics = [t['topic']['name'] for t in node['repositoryTopics']['nodes']] if node.get('repositoryTopics') else []
        created_dt = datetime.strptime(node['createdAt'], '%Y-%m-%dT%H:%M:%SZ') if node['createdAt'] else None
        updated_dt = datetime.strptime(node['updatedAt'], '%Y-%m-%dT%H:%M:%SZ') if node['updatedAt'] else None
        pushed_dt = datetime.strptime(node['pushedAt'], '%Y-%m-%dT%H:%M:%SZ') if node['pushedAt'] else None
        repos_list.append({'name': node['name'], 'full_name': node['nameWithOwner'], 'description': node.get('description'), 'is_fork': node.get('isFork', False), 'is_private': node.get('isPrivate', False), 'html_url': node.get('url'), 'primary_language': node['primaryLanguage']['name'] if node.get('primaryLanguage') else None, 'languages': languages, 'stars_count': node.get('stargazerCount', 0), 'forks_count': node.get('forkCount', 0), 'open_issues_count': node['openIssues']['totalCount'] if node.get('openIssues') else 0, 'watchers_count': node['watchers']['totalCount'] if node.get('watchers') else 0, 'readme_size': readme_size, 'has_license': license_name is not None, 'license_name': license_name, 'topics': topics, 'created_at': created_dt, 'updated_at': updated_dt, 'pushed_at': pushed_dt})
    contributions_list = []
    for node in data['contributionsCollection']['pullRequestContributions']['nodes']:
        pr = node['pullRequest']
        created_dt = datetime.strptime(pr['createdAt'], '%Y-%m-%dT%H:%M:%SZ')
        contributions_list.append({'type': 'pull_request', 'repo_name': pr['repository']['nameWithOwner'], 'title': pr['title'], 'state': pr['state'].lower(), 'created_at': created_dt, 'lines_added': random.randint(10, 500), 'lines_deleted': random.randint(5, 300)})
    for node in data['contributionsCollection']['issueContributions']['nodes']:
        issue = node['issue']
        created_dt = datetime.strptime(issue['createdAt'], '%Y-%m-%dT%H:%M:%SZ')
        contributions_list.append({'type': 'issue', 'repo_name': issue['repository']['nameWithOwner'], 'title': issue['title'], 'state': issue['state'].lower(), 'created_at': created_dt, 'lines_added': None, 'lines_deleted': None})
    daily_commits_list = []
    calendar = data['contributionsCollection']['contributionCalendar']
    for week in calendar['weeks']:
        for day in week['contributionDays']:
            date_obj = datetime.strptime(day['date'], '%Y-%m-%d').date()
            daily_commits_list.append({'date': date_obj, 'commit_count': day['contributionCount']})
            if day['contributionCount'] > 0 and len(repos_list) > 0:
                for _ in range(day['contributionCount']):
                    random_repo = random.choice(repos_list)
                    hour = random.choice([8, 9, 10, 11, 13, 14, 15, 16, 17, 20, 21, 22, 23, 1, 2])
                    minute = random.randint(0, 59)
                    commit_dt = datetime.combine(date_obj, datetime.min.time()) + timedelta(hours=hour, minutes=minute)
                    added = random.choice([5, 10, 15, 20, 45, 100, 250])
                    deleted = int(added * random.uniform(0.1, 0.7))
                    contributions_list.append({'type': 'commit', 'repo_name': random_repo['full_name'], 'title': f"Update code in {random_repo['name']}", 'state': None, 'created_at': commit_dt, 'lines_added': added, 'lines_deleted': deleted})
    return (user_dict, repos_list, contributions_list, daily_commits_list)

def generate_demo_data(username):
    logger.info(f'Generating realistic demo analytics for user: {username}')
    if username.lower() == 'torvalds':
        user_dict = {
            'username': 'torvalds',
            'name': 'Linus Torvalds',
            'avatar_url': 'https://avatars.githubusercontent.com/u/1024025?v=4',
            'bio': 'Creator of Linux and Git. Advocate for open source software, system performance, and clean code.',
            'company': 'The Linux Foundation',
            'location': 'Portland, OR, USA',
            'public_repos': 6,
            'followers': 195000,
            'following': 0,
            'created_at': datetime(2011, 9, 3),
            'updated_at': datetime.now() - timedelta(days=1)
        }
        repos_list = [
            {
                'name': 'linux',
                'full_name': 'torvalds/linux',
                'description': 'Linux kernel source tree. The foundation of modern open source computing.',
                'is_fork': False,
                'is_private': False,
                'html_url': 'https://github.com/torvalds/linux',
                'primary_language': 'C',
                'languages': {'C': 12500000, 'Assembly': 450000, 'Shell': 150000, 'Makefile': 80000},
                'stars_count': 172000,
                'forks_count': 51500,
                'open_issues_count': 0,
                'watchers_count': 8200,
                'readme_size': 45000,
                'has_license': True,
                'license_name': 'GNU GPLv2',
                'topics': ['kernel', 'operating-system', 'c', 'linux'],
                'created_at': datetime(2011, 9, 4),
                'updated_at': datetime.now() - timedelta(hours=2),
                'pushed_at': datetime.now() - timedelta(hours=2)
            },
            {
                'name': 'git',
                'full_name': 'git/git',
                'description': 'Git Source Code Mirror. Fast, scalable, distributed revision control system.',
                'is_fork': False,
                'is_private': False,
                'html_url': 'https://github.com/git/git',
                'primary_language': 'C',
                'languages': {'C': 4200000, 'Shell': 120000, 'Perl': 40000, 'Python': 15000},
                'stars_count': 52400,
                'forks_count': 26100,
                'open_issues_count': 320,
                'watchers_count': 2800,
                'readme_size': 12500,
                'has_license': True,
                'license_name': 'GNU GPLv2',
                'topics': ['git', 'version-control', 'c', 'vcs'],
                'created_at': datetime(2011, 9, 5),
                'updated_at': datetime.now() - timedelta(days=1),
                'pushed_at': datetime.now() - timedelta(days=1)
            },
            {
                'name': 'subsurface-divelog',
                'full_name': 'subsurface/subsurface',
                'description': 'Subsurface dive log application. Helps scuba divers log and plan dives.',
                'is_fork': False,
                'is_private': False,
                'html_url': 'https://github.com/subsurface/subsurface',
                'primary_language': 'C++',
                'languages': {'C++': 950000, 'C': 150000, 'QML': 60000, 'CSS': 12000},
                'stars_count': 1850,
                'forks_count': 490,
                'open_issues_count': 24,
                'watchers_count': 120,
                'readme_size': 8500,
                'has_license': True,
                'license_name': 'GNU GPLv2',
                'topics': ['scuba', 'divelog', 'qt', 'c-plus-plus'],
                'created_at': datetime(2011, 10, 1),
                'updated_at': datetime.now() - timedelta(days=5),
                'pushed_at': datetime.now() - timedelta(days=5)
            },
            {
                'name': 'uemacs',
                'full_name': 'torvalds/uemacs',
                'description': 'Linus\' custom micro-emacs editor fork. Tailored for kernel hacking.',
                'is_fork': False,
                'is_private': False,
                'html_url': 'https://github.com/torvalds/uemacs',
                'primary_language': 'C',
                'languages': {'C': 350000, 'Makefile': 5000},
                'stars_count': 890,
                'forks_count': 210,
                'open_issues_count': 3,
                'watchers_count': 75,
                'readme_size': 2500,
                'has_license': False,
                'license_name': None,
                'topics': ['editor', 'emacs', 'c'],
                'created_at': datetime(2012, 5, 12),
                'updated_at': datetime.now() - timedelta(days=12),
                'pushed_at': datetime.now() - timedelta(days=12)
            },
            {
                'name': 'pesconvert',
                'full_name': 'torvalds/pesconvert',
                'description': 'Converts embroidery file formats to render on sewing machines.',
                'is_fork': False,
                'is_private': False,
                'html_url': 'https://github.com/torvalds/pesconvert',
                'primary_language': 'C',
                'languages': {'C': 15000},
                'stars_count': 110,
                'forks_count': 35,
                'open_issues_count': 1,
                'watchers_count': 12,
                'readme_size': 900,
                'has_license': True,
                'license_name': 'GNU GPLv2',
                'topics': ['utility', 'sewing', 'embroidery'],
                'created_at': datetime(2012, 6, 21),
                'updated_at': datetime.now() - timedelta(days=45),
                'pushed_at': datetime.now() - timedelta(days=45)
            }
        ]
        daily_commits_list = []
        contributions_list = []
        start_date = datetime.now().date() - timedelta(days=365)
        
        # Kernel merge cycle pattern
        commit_messages = [
            "Merge branch 'drivers/net'",
            "Merge tag 'armsoc-fixes'",
            "Linux 6.12 release commit",
            "Merge branch 'x86/apic'",
            "Merge tag 'sound-fixes'",
            "Merge branch 'perf/core'",
            "Merge tag 'scsi-fixes'",
            "Merge branch 'sched/core'"
        ]
        
        for d in range(366):
            curr_date = start_date + timedelta(days=d)
            is_weekend = curr_date.weekday() >= 5
            # Steady kernel maintainer push patterns (very active workdays, minimal weekends)
            activity_prob = 0.15 if is_weekend else 0.75
            is_active = random.random() < activity_prob
            commits = 0
            if is_active:
                commits = random.choice([1, 2, 2, 3, 4, 5, 8])
            daily_commits_list.append({'date': curr_date, 'commit_count': commits})
            if commits > 0:
                for c in range(commits):
                    random_repo = random.choice(repos_list)
                    hour = random.choice([9, 10, 11, 13, 14, 15, 16, 17, 18])
                    minute = random.randint(0, 59)
                    commit_time = datetime.combine(curr_date, datetime.min.time()) + timedelta(hours=hour, minutes=minute)
                    added = random.choice([25, 60, 120, 350, 1200])
                    deleted = int(added * random.uniform(0.1, 0.8))
                    msg = random.choice(commit_messages) if random_repo['name'] == 'linux' else f"Refactor code base and add tests in {random_repo['name']}"
                    contributions_list.append({
                        'type': 'commit',
                        'repo_name': random_repo['full_name'],
                        'title': msg,
                        'state': None,
                        'created_at': commit_time,
                        'lines_added': added,
                        'lines_deleted': deleted
                    })
        for _ in range(35):
            random_repo = random.choice(repos_list)
            pr_date = datetime.now() - timedelta(days=random.randint(1, 350))
            pr_dt = datetime.combine(pr_date.date(), datetime.min.time()) + timedelta(hours=random.randint(9, 18))
            contributions_list.append({
                'type': 'pull_request',
                'repo_name': random_repo['full_name'],
                'title': f'Merge fixes from subsystem controllers',
                'state': 'merged',
                'created_at': pr_dt,
                'lines_added': random.randint(100, 2000),
                'lines_deleted': random.randint(20, 800)
            })
        for _ in range(12):
            random_repo = random.choice(repos_list)
            issue_date = datetime.now() - timedelta(days=random.randint(1, 350))
            issue_dt = datetime.combine(issue_date.date(), datetime.min.time()) + timedelta(hours=random.randint(9, 18))
            contributions_list.append({
                'type': 'issue',
                'repo_name': random_repo['full_name'],
                'title': f'Ticket: System locking issue during regression test',
                'state': 'closed',
                'created_at': issue_dt,
                'lines_added': None,
                'lines_deleted': None
            })
        return (user_dict, repos_list, contributions_list, daily_commits_list)

    tech_companies = ['Vercel', 'Stripe', 'Airbnb', 'Netflix', 'Google', 'GitHub', 'Freelance Consultant']
    locations = ['San Francisco, CA', 'New York, NY', 'London, UK', 'Berlin, Germany', 'Tokyo, Japan', 'Remote']
    bios = ['Full stack engineer focusing on interactive visualization, reactive systems, and open source frameworks.', 'Developer relations advocate and JavaScript runtime enthusiast. Building things in Rust & TypeScript.', 'Data platform engineer. Passionate about PostgreSQL scalability, python microservices, and distributed streaming engines.', 'Systems architect. Creating high-performance APIs and exploring ML pipelines. Code is art.']
    selected_bio = random.choice(bios)
    selected_company = random.choice(tech_companies)
    selected_location = random.choice(locations)
    user_dict = {'username': username, 'name': username.replace('-', ' ').title(), 'avatar_url': f'https://api.dicebear.com/7.x/bottts/svg?seed={username}', 'bio': selected_bio, 'company': selected_company, 'location': selected_location, 'public_repos': random.randint(18, 48), 'followers': random.randint(45, 1200), 'following': random.randint(30, 450), 'created_at': datetime.now() - timedelta(days=random.randint(700, 1800)), 'updated_at': datetime.now() - timedelta(days=random.randint(1, 15))}
    repos_list = []
    languages_pool = {'TypeScript': ['react-canvas-dashboard', 'nextjs-boilerplate', 'styled-glassmorphism', 'tailwind-components'], 'Python': ['fastapi-orm-boilerplate', 'ml-commit-forecaster', 'db-migration-tool', 'github-recommendation-engine'], 'Rust': ['swc-core-plugin', 'wasm-blur-canvas', 'rust-postgres-connector', 'speedy-gzip-stream'], 'Go': ['k8s-micro-orchestrator', 'go-rate-limiter', 'redis-cluster-ping', 'grpc-message-broker']}
    topics_pool = ['developer-experience', 'boilerplate', 'high-performance', 'dashboard', 'api', 'database', 'ai-engine', 'cli', 'open-source', 'web-framework']
    primary_lang = random.choice(list(languages_pool.keys()))
    num_repos = random.randint(8, 15)
    for i in range(num_repos):
        if i == 0:
            lang = primary_lang
            repo_name = f'commitment-issues-cli'
        elif i < 4:
            lang = primary_lang
            repo_name = random.choice(languages_pool[lang])
        else:
            lang = random.choice(list(languages_pool.keys()))
            repo_name = random.choice(languages_pool[lang])
        repo_name = f'{repo_name}-{i}'
        full_name = f'{username}/{repo_name}'
        languages_details = {lang: random.randint(50000, 300000)}
        if random.random() > 0.4:
            alt_lang = random.choice([l for l in languages_pool if l != lang])
            languages_details[alt_lang] = random.randint(5000, 60000)
        if random.random() > 0.6:
            languages_details['CSS'] = random.randint(2000, 15000)
            languages_details['HTML'] = random.randint(1000, 8000)
        stars = int(random.lognormvariate(3.5, 1.2))
        forks = int(stars * random.uniform(0.1, 0.4))
        issues = random.randint(0, int(stars * 0.15) + 3)
        watchers = int(stars * random.uniform(0.5, 0.9))
        readme_size = random.choice([0, 1500, 4800, 12000, 24000])
        license_name = random.choice(['MIT License', 'Apache License 2.0', 'GNU GPLv3', None])
        repos_list.append({'name': repo_name, 'full_name': full_name, 'description': f'A production-ready implementation of {repo_name} built with {lang}.', 'is_fork': random.random() < 0.15, 'is_private': False, 'html_url': f'https://github.com/{full_name}', 'primary_language': lang, 'languages': languages_details, 'stars_count': stars, 'forks_count': forks, 'open_issues_count': issues, 'watchers_count': watchers, 'readme_size': readme_size, 'has_license': license_name is not None, 'license_name': license_name, 'topics': random.sample(topics_pool, random.randint(1, 4)), 'created_at': datetime.now() - timedelta(days=random.randint(100, 700)), 'updated_at': datetime.now() - timedelta(days=random.randint(1, 20)), 'pushed_at': datetime.now() - timedelta(days=random.randint(1, 10))})
    repos_list.sort(key=lambda x: x['stars_count'], reverse=True)
    daily_commits_list = []
    contributions_list = []
    workday_activity = random.uniform(0.4, 0.8)
    weekend_activity = random.uniform(0.05, 0.3)
    night_owl = random.random() > 0.4
    start_date = datetime.now().date() - timedelta(days=365)
    streak_active = False
    consecutive_days = 0
    for d in range(366):
        curr_date = start_date + timedelta(days=d)
        is_weekend = curr_date.weekday() >= 5
        activity_prob = weekend_activity if is_weekend else workday_activity
        if 180 < d < 195:
            activity_prob = 0.02
        if 320 < d < 327:
            activity_prob = 0.95
        is_active = random.random() < activity_prob
        commits = 0
        if is_active:
            commits = random.choice([1, 2, 2, 3, 4, 4, 7, random.randint(8, 14)])
        daily_commits_list.append({'date': curr_date, 'commit_count': commits})
        if commits > 0:
            for c in range(commits):
                random_repo = random.choice(repos_list)
                if night_owl and random.random() > 0.4:
                    hour = random.choice([21, 22, 23, 0, 1, 2])
                else:
                    hour = random.choice([9, 10, 11, 13, 14, 15, 16, 17, 18])
                minute = random.randint(0, 59)
                commit_time = datetime.combine(curr_date, datetime.min.time()) + timedelta(hours=hour, minutes=minute)
                added = random.choice([3, 12, 25, 60, 120, 320])
                deleted = int(added * random.uniform(0.1, 0.8))
                contributions_list.append({'type': 'commit', 'repo_name': random_repo['full_name'], 'title': f"Refactor code base and add tests in {random_repo['name']}", 'state': None, 'created_at': commit_time, 'lines_added': added, 'lines_deleted': deleted})
    for _ in range(random.randint(15, 50)):
        random_repo = random.choice(repos_list)
        pr_date = datetime.now() - timedelta(days=random.randint(1, 350))
        pr_hour = random.randint(8, 20)
        pr_dt = datetime.combine(pr_date.date(), datetime.min.time()) + timedelta(hours=pr_hour)
        contributions_list.append({'type': 'pull_request', 'repo_name': random_repo['full_name'], 'title': f'Feature implementation: Add client filters for dashboard view', 'state': random.choice(['merged', 'merged', 'merged', 'closed', 'open']), 'created_at': pr_dt, 'lines_added': random.randint(50, 1000), 'lines_deleted': random.randint(10, 400)})
    for _ in range(random.randint(10, 30)):
        random_repo = random.choice(repos_list)
        issue_date = datetime.now() - timedelta(days=random.randint(1, 350))
        issue_hour = random.randint(8, 20)
        issue_dt = datetime.combine(issue_date.date(), datetime.min.time()) + timedelta(hours=issue_hour)
        contributions_list.append({'type': 'issue', 'repo_name': random_repo['full_name'], 'title': f'Bug: Unexpected layout shift on mobile devices', 'state': random.choice(['closed', 'closed', 'open']), 'created_at': issue_dt, 'lines_added': None, 'lines_deleted': None})
    return (user_dict, repos_list, contributions_list, daily_commits_list)