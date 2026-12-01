# Copy to env.sh and fill in. Scripts source env.sh from the repo root.
export TB="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export OPENAI_API_KEY="<your key>"                 # key for the OpenAI-compatible endpoint
export JUDGE_BASE_URL="https://<your-endpoint>/v1" # serves the agent and judge model
export PATH="$TB/env/bin:$PATH"
cd "$TB"
