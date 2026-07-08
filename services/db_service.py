import os
import logging
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models.base import Base
from models.user import User
from models.repository import Repository
from models.contribution import Contribution, ContributionDaily
from models.watchlist import WatchlistItem
from dotenv import load_dotenv
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('db_service')
load_dotenv()
DATABASE_URL = os.getenv('DATABASE_URL')
if not DATABASE_URL:
    DATABASE_URL = 'sqlite:///commitment_issues.db'
    logger.info('DATABASE_URL not found in environment. Falling back to SQLite: sqlite:///commitment_issues.db')
connect_args = {}
if DATABASE_URL.startswith('sqlite'):
    connect_args = {'check_same_thread': False}
try:
    engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
    with engine.connect() as conn:
        pass
except Exception as e:
    logger.warning(f'Failed to connect to primary database: {e}. Falling back to local SQLite.')
    DATABASE_URL = 'sqlite:///commitment_issues.db'
    connect_args = {'check_same_thread': False}
    engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    try:
        Base.metadata.create_all(bind=engine)
        logger.info('Database tables initialized successfully.')
    except Exception as e:
        logger.error(f'Error initializing database: {e}')
        raise e

def get_db_session():
    session = SessionLocal()
    try:
        return session
    except Exception as e:
        session.rollback()
        raise e

def save_developer_data(user_dict, repos_list, contributions_list, daily_commits_list):
    session = SessionLocal()
    try:
        username = user_dict['username']
        existing_user = session.query(User).filter(User.username == username).first()
        if existing_user:
            logger.info(f'User {username} already exists. Cleaning up old records before re-import...')
            session.delete(existing_user)
            session.commit()
        db_user = User(username=user_dict['username'], name=user_dict.get('name'), avatar_url=user_dict.get('avatar_url'), bio=user_dict.get('bio'), company=user_dict.get('company'), location=user_dict.get('location'), public_repos=user_dict.get('public_repos', 0), followers=user_dict.get('followers', 0), following=user_dict.get('following', 0), created_at=user_dict.get('created_at'), updated_at=user_dict.get('updated_at'), fetched_at=datetime.utcnow())
        session.add(db_user)
        session.flush()
        for repo in repos_list:
            db_repo = Repository(user_id=db_user.id, name=repo['name'], full_name=repo['full_name'], description=repo.get('description'), is_fork=repo.get('is_fork', False), is_private=repo.get('is_private', False), html_url=repo.get('html_url'), primary_language=repo.get('primary_language'), languages=repo.get('languages', {}), stars_count=repo.get('stars_count', 0), forks_count=repo.get('forks_count', 0), open_issues_count=repo.get('open_issues_count', 0), watchers_count=repo.get('watchers_count', 0), readme_size=repo.get('readme_size', 0), has_license=repo.get('has_license', False), license_name=repo.get('license_name'), topics=repo.get('topics', []), created_at=repo.get('created_at'), updated_at=repo.get('updated_at'), pushed_at=repo.get('pushed_at'))
            session.add(db_repo)
        for contrib in contributions_list:
            db_contrib = Contribution(user_id=db_user.id, type=contrib['type'], repo_name=contrib['repo_name'], title=contrib.get('title'), state=contrib.get('state'), created_at=contrib['created_at'], lines_added=contrib.get('lines_added'), lines_deleted=contrib.get('lines_deleted'))
            session.add(db_contrib)
        for daily in daily_commits_list:
            db_daily = ContributionDaily(user_id=db_user.id, date=daily['date'], commit_count=daily.get('commit_count', 0))
            session.add(db_daily)
        session.commit()
        logger.info(f'Successfully saved all profile data for {username} to database.')
        return db_user.id
    except Exception as e:
        session.rollback()
        logger.error(f'Error saving developer data: {e}')
        raise e
    finally:
        session.close()

def get_developer_profile(username):
    session = SessionLocal()
    try:
        user = session.query(User).filter(User.username == username).first()
        if not user:
            return None
        repos = session.query(Repository).filter(Repository.user_id == user.id).all()
        contributions = session.query(Contribution).filter(Contribution.user_id == user.id).all()
        daily = session.query(ContributionDaily).filter(ContributionDaily.user_id == user.id).all()
        daily_list = [{'date': d.date, 'commit_count': d.commit_count} for d in daily]
        return {'user': user, 'repositories': repos, 'contributions': contributions, 'daily_contributions': daily_list}
    except Exception as e:
        logger.error(f'Error loading developer profile: {e}')
        return None
    finally:
        session.close()

def get_watchlist(user_id):
    session = SessionLocal()
    try:
        return session.query(WatchlistItem).filter(WatchlistItem.user_id == user_id).all()
    except Exception as e:
        logger.error(f'Error loading watchlist: {e}')
        return []
    finally:
        session.close()

def add_to_watchlist(user_id, repo_data):
    session = SessionLocal()
    try:
        existing = session.query(WatchlistItem).filter(WatchlistItem.user_id == user_id, WatchlistItem.repo_full_name == repo_data['repo_full_name']).first()
        if existing:
            return existing
        item = WatchlistItem(user_id=user_id, repo_full_name=repo_data['repo_full_name'], repo_url=repo_data['repo_url'], description=repo_data.get('description'), primary_language=repo_data.get('primary_language'), stars=repo_data.get('stars', 0), forks=repo_data.get('forks', 0), difficulty_level=repo_data.get('difficulty_level'))
        session.add(item)
        session.commit()
        return item
    except Exception as e:
        session.rollback()
        logger.error(f'Error adding to watchlist: {e}')
        raise e
    finally:
        session.close()

def remove_from_watchlist(user_id, repo_full_name):
    session = SessionLocal()
    try:
        item = session.query(WatchlistItem).filter(WatchlistItem.user_id == user_id, WatchlistItem.repo_full_name == repo_full_name).first()
        if item:
            session.delete(item)
            session.commit()
            return True
        return False
    except Exception as e:
        session.rollback()
        logger.error(f'Error removing from watchlist: {e}')
        raise e
    finally:
        session.close()