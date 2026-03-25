import os
from dotenv import load_dotenv
import requests
from logging_config import get_logger

load_dotenv()
logger = get_logger(__name__)

username = os.getenv('PROXY_LOGIN')
password = os.getenv('PROXY_PW')
country = os.getenv('PROXY_COUNTRY', 'PL')
enabled = os.getenv('PROXY_ENABLED', 'false').lower() == 'true'

def get_proxy_config(session_id=None):
    """
    Get proxy with optional session stickiness.
    session_id ensures same IP across multiple requests.
    """
    if not enabled or not username or not password:
        return None

    # Add session parameter to keep same IP (Oxylabs format: customer-USERNAME-sessid-ID)
    # IMPORTANT: Use http:// scheme for BOTH http and https
    # When proxying HTTPS, requests uses HTTP CONNECT method to the proxy
    if session_id:
        proxy_url = f'http://customer-{username}-sessid-{session_id}:{password}@{country}-pr.oxylabs.io:20000'
    else:
        proxy_url = f'http://customer-{username}:{password}@{country}-pr.oxylabs.io:20000'

    return {
        'http': proxy_url,
        'https': proxy_url,  # Use http:// for HTTPS too - proxy tunneling via CONNECT
    }

def get_requests_session(session_id=None):
    """Get requests session with same proxy as browser."""
    session = requests.Session()
    proxy_config = get_proxy_config(session_id)
    
    if proxy_config:
        session.proxies.update(proxy_config)
    
    return session

def get_browser_proxy_config(session_id=None):
    """Browser proxy with session stickiness."""
    config = get_proxy_config(session_id)
    return config['https'] if config else None

def get_proxy_url():
    """Get the base proxy URL (used by both browser and requests)."""
    if not enabled or not username or not password:
        return None

    return f'http://customer-{username}:{password}@{country}-pr.oxylabs.io:20000'