-- 1. Users Table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(200),
    avatar_url VARCHAR(500),
    bio TEXT,
    company VARCHAR(200),
    location VARCHAR(200),
    public_repos INTEGER DEFAULT 0,
    followers INTEGER DEFAULT 0,
    following INTEGER DEFAULT 0,
    created_at TIMESTAMP WITHOUT TIME ZONE,
    updated_at TIMESTAMP WITHOUT TIME ZONE,
    fetched_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);

-- 2. Repositories Table
CREATE TABLE IF NOT EXISTS repositories (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    name VARCHAR(200) NOT NULL,
    full_name VARCHAR(300) NOT NULL,
    description TEXT,
    is_fork BOOLEAN DEFAULT FALSE,
    is_private BOOLEAN DEFAULT FALSE,
    html_url VARCHAR(500),
    primary_language VARCHAR(100),
    languages JSONB, -- Map of {Language: bytes}
    stars_count INTEGER DEFAULT 0,
    forks_count INTEGER DEFAULT 0,
    open_issues_count INTEGER DEFAULT 0,
    watchers_count INTEGER DEFAULT 0,
    readme_size INTEGER DEFAULT 0,
    has_license BOOLEAN DEFAULT FALSE,
    license_name VARCHAR(150),
    topics JSONB, -- List of strings
    created_at TIMESTAMP WITHOUT TIME ZONE,
    updated_at TIMESTAMP WITHOUT TIME ZONE,
    pushed_at TIMESTAMP WITHOUT TIME ZONE,
    CONSTRAINT fk_repos_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_repos_user_id ON repositories(user_id);
CREATE INDEX IF NOT EXISTS idx_repos_primary_lang ON repositories(primary_language);

-- 3. Contributions Table (Commits, Pull Requests, Issues)
CREATE TABLE IF NOT EXISTS contributions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    type VARCHAR(50) NOT NULL, -- 'commit', 'pull_request', 'issue'
    repo_name VARCHAR(200) NOT NULL,
    title VARCHAR(500),
    state VARCHAR(50), -- 'open', 'closed', 'merged'
    created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
    lines_added INTEGER,
    lines_deleted INTEGER,
    CONSTRAINT fk_contributions_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_contributions_user_id ON contributions(user_id);
CREATE INDEX IF NOT EXISTS idx_contributions_type ON contributions(type);
CREATE INDEX IF NOT EXISTS idx_contributions_created_at ON contributions(created_at);

-- 4. Contribution Daily Aggregations (Heatmap Optimization)
CREATE TABLE IF NOT EXISTS contribution_daily (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    date DATE NOT NULL,
    commit_count INTEGER DEFAULT 0,
    CONSTRAINT fk_daily_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_daily_user_date ON contribution_daily(user_id, date);

-- 5. Open Source Watchlist Table
CREATE TABLE IF NOT EXISTS watchlist (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    repo_full_name VARCHAR(300) NOT NULL,
    repo_url VARCHAR(500) NOT NULL,
    description TEXT,
    primary_language VARCHAR(100),
    stars INTEGER DEFAULT 0,
    forks INTEGER DEFAULT 0,
    difficulty_level VARCHAR(50), -- 'Beginner Friendly', 'Intermediate', 'Advanced'
    added_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_watchlist_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT uq_watchlist_user_repo UNIQUE (user_id, repo_full_name)
);

CREATE INDEX IF NOT EXISTS idx_watchlist_user_id ON watchlist(user_id);
