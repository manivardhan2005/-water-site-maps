import urllib.request
import urllib.error

sites = [
    "https://dcwater.com",
    "https://wsscwater.com",
    "https://princewilliamwater.org",
    "https://loudounwater.org",
    "https://nwc.com.sa"
]

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

print("Checking connectivity...")
for site in sites:
    try:
        req = urllib.request.Request(site, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as response:
            print(f"{site}: {response.getcode()}")
    except urllib.error.HTTPError as e:
        print(f"{site}: Failed - HTTP {e.code}")
    except urllib.error.URLError as e:
        print(f"{site}: Failed - {e.reason}")
    except Exception as e:
        print(f"{site}: Failed - {e}")
