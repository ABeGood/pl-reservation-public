"""Test proxy configuration to debug 403 Forbidden error."""
from proxy.proxy_config import get_requests_session, get_proxy_config
import requests

print("Testing proxy configuration...")
print()

# Test 1: Get proxy config
proxy_config = get_proxy_config(session_id="test123")
print("Proxy config:")
print(f"  http: {proxy_config['http']}")
print(f"  https: {proxy_config['https']}")
print()

# Test 2: Simple request with proxy
print("Test 2: Making request to https://httpbin.org/ip with proxy...")
try:
    session = get_requests_session(session_id="test123")
    response = session.get("https://httpbin.org/ip", timeout=10)
    print(f"✅ Success! Status: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"❌ Error: {e}")
print()

# Test 3: Request to actual target site WITH session ID
print("Test 3: Making request to https://olsztyn.uw.gov.pl with proxy (with session)...")
try:
    session = get_requests_session(session_id="test123")
    response = session.get("https://olsztyn.uw.gov.pl/wizytakartapolaka/", timeout=10)
    print(f"✅ Success! Status: {response.status_code}")
    print(f"Page title length: {len(response.text)}")
except Exception as e:
    print(f"❌ Error: {e}")
print()

# Test 4: Request WITHOUT session ID
print("Test 4: Making request to https://olsztyn.uw.gov.pl with proxy (NO session)...")
try:
    session = get_requests_session(session_id=None)
    response = session.get("https://olsztyn.uw.gov.pl/wizytakartapolaka/", timeout=10)
    print(f"✅ Success! Status: {response.status_code}")
    print(f"Page title length: {len(response.text)}")
except Exception as e:
    print(f"❌ Error: {e}")
print()

# Test 5: Request WITHOUT any proxy
print("Test 5: Making request to https://olsztyn.uw.gov.pl WITHOUT proxy...")
try:
    response = requests.get("https://olsztyn.uw.gov.pl/wizytakartapolaka/", timeout=10)
    print(f"✅ Success! Status: {response.status_code}")
    print(f"Page title length: {len(response.text)}")
except Exception as e:
    print(f"❌ Error: {e}")
