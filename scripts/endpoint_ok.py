"""Exit 0 if the model endpoint answers a tiny chat request with the `default` model, else 1."""
import os
import sys

import httpx

try:
    r = httpx.post(os.environ["JUDGE_BASE_URL"] + "/chat/completions",
                   headers={"Authorization": "Bearer " + os.environ["OPENAI_API_KEY"]},
                   json={"model": "default", "messages": [{"role": "user", "content": "say ok"}], "max_tokens": 5},
                   timeout=120)
    sys.exit(0 if r.status_code == 200 else 1)
except Exception:  # noqa: BLE001
    sys.exit(1)
