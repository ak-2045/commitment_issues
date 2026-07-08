import pandas as pd
import json
import io
from datetime import datetime

def export_to_json(profile):
    user = profile['user']
    repos = profile['repositories']
    contributions = profile['contributions']
    user_data = {'username': user.username, 'name': user.name, 'avatar_url': user.avatar_url, 'bio': user.bio, 'company': user.company, 'location': user.location, 'public_repos': user.public_repos, 'followers': user.followers, 'following': user.following, 'created_at': user.created_at.isoformat() if user.created_at else None, 'fetched_at': user.fetched_at.isoformat() if user.fetched_at else None}
    repos_data = []
    for r in repos:
        repos_data.append({'name': r.name, 'full_name': r.full_name, 'description': r.description, 'is_fork': r.is_fork, 'primary_language': r.primary_language, 'stars_count': r.stars_count, 'forks_count': r.forks_count, 'open_issues_count': r.open_issues_count, 'readme_size': r.readme_size, 'license': r.license_name, 'topics': r.topics, 'created_at': r.created_at.isoformat() if r.created_at else None})
    contribs_data = []
    for c in contributions:
        contribs_data.append({'type': c.type, 'repo_name': c.repo_name, 'title': c.title, 'state': c.state, 'created_at': c.created_at.isoformat(), 'lines_added': c.lines_added, 'lines_deleted': c.lines_deleted})
    export_dict = {'profile': user_data, 'repositories': repos_data, 'contributions': contribs_data, 'exporter': 'Commitment Issues GitHub Analytics Platform', 'exported_at': datetime.utcnow().isoformat()}
    return json.dumps(export_dict, indent=2).encode('utf-8')

def export_to_csv(profile):
    repos = profile['repositories']
    rows = []
    for r in repos:
        rows.append({'Repository Name': r.name, 'Full Name': r.full_name, 'Primary Language': r.primary_language, 'Stars': r.stars_count, 'Forks': r.forks_count, 'Open Issues': r.open_issues_count, 'README Size (Bytes)': r.readme_size, 'License': r.license_name or 'None', 'Created Date': r.created_at.strftime('%Y-%m-%d') if r.created_at else ''})
    df = pd.DataFrame(rows)
    return df.to_csv(index=False).encode('utf-8')

def export_to_excel(profile):
    user = profile['user']
    repos = profile['repositories']
    contributions = profile['contributions']
    df_user = pd.DataFrame([{'Username': user.username, 'Name': user.name or 'N/A', 'Bio': user.bio or 'N/A', 'Company': user.company or 'N/A', 'Location': user.location or 'N/A', 'Public Repositories': user.public_repos, 'Followers': user.followers, 'Following': user.following, 'Profile Created At': user.created_at.strftime('%Y-%m-%d') if user.created_at else 'N/A', 'Fetched At': user.fetched_at.strftime('%Y-%m-%d %H:%M') if user.fetched_at else 'N/A'}])
    repo_rows = []
    for r in repos:
        repo_rows.append({'Repository': r.name, 'Stars': r.stars_count, 'Forks': r.forks_count, 'Open Issues': r.open_issues_count, 'Primary Language': r.primary_language or 'N/A', 'README Size (B)': r.readme_size, 'License': r.license_name or 'None', 'Fork?': 'Yes' if r.is_fork else 'No', 'Created At': r.created_at.strftime('%Y-%m-%d') if r.created_at else 'N/A', 'Pushed At': r.pushed_at.strftime('%Y-%m-%d') if r.pushed_at else 'N/A'})
    df_repos = pd.DataFrame(repo_rows)
    contrib_rows = []
    for c in contributions:
        contrib_rows.append({'Type': c.type.upper(), 'Repository': c.repo_name, 'Title/Message': c.title or '', 'State': c.state or 'N/A', 'Date': c.created_at.strftime('%Y-%m-%d %H:%M'), 'Lines Added': c.lines_added or 0, 'Lines Deleted': c.lines_deleted or 0})
    df_contribs = pd.DataFrame(contrib_rows)
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        df_user.to_excel(writer, sheet_name='Profile Overview', index=False)
        df_repos.to_excel(writer, sheet_name='Repositories', index=False)
        df_contribs.to_excel(writer, sheet_name='Contribution Log', index=False)
    return buffer.getvalue()