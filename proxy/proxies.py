import urllib.request
from dotenv import load_dotenv
import os
from proxy_config import get_proxy_url

load_dotenv()


username = os.getenv('PROXY_LOGIN')
password = os.getenv('PROXY_PW')
country = 'PL'

# entry = ('https://customer-%s:%s@%s-pr.oxylabs.io:20000' %
#     (username, password, country))

# entry = ('http://customer-%s-cc-%s:%s@pr.oxylabs.io:7777' %
#     (username, country, password))

entry = get_proxy_url()

query = urllib.request.ProxyHandler({
    'http': entry,
    'https': entry,
})

execute = urllib.request.build_opener(query)
print(execute.open('https://ip.oxylabs.io/location').read())