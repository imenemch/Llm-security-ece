"""Check the OpenRouter key status without printing it."""
import os
import httpx
from course_llm.client import load_course_env
load_course_env()
r = httpx.get('https://openrouter.ai/api/v1/key', timeout=30,
              headers={'Authorization': 'Bearer ' + (os.getenv('OPENROUTER_API_KEY') or '')})
print('key status', r.status_code)
if r.status_code != 200:
    raise SystemExit(r.json().get('error', {}).get('message'))
print({k: r.json()['data'].get(k) for k in ('limit_remaining', 'is_free_tier', 'expires_at')})
