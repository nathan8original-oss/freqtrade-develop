#!/usr/bin/env bash
set -euo pipefail

# Render injects PORT; Freqtrade's API must listen on that same port.
export RENDER_PORT="${PORT:-10000}"

python - <<'PY'
import json
import os
from pathlib import Path

path = Path("user_data/config.json")
config = json.loads(path.read_text(encoding="utf-8"))
api = config.setdefault("api_server", {})

api["enabled"] = True
api["listen_ip_address"] = "0.0.0.0"
api["listen_port"] = int(os.environ.get("PORT", "10000"))
api["username"] = os.environ.get("FT_API_USERNAME", "neural")
api["password"] = os.environ.get("FT_API_PASSWORD", "")
api["jwt_secret_key"] = os.environ.get("FT_JWT_SECRET", "")
api["ws_token"] = os.environ.get("FT_WS_TOKEN", "")

missing = [name for name in ("FT_API_PASSWORD", "FT_JWT_SECRET", "FT_WS_TOKEN") if not os.environ.get(name)]
if missing:
    raise SystemExit("Missing Render environment variables: " + ", ".join(missing))

path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
PY

# Install the official FreqUI frontend if it is missing from this source install.
if [ ! -f "$(python -c 'import freqtrade.rpc.api_server.web_ui as w; from pathlib import Path; print(Path(w.__file__).parent / "ui/installed/index.html")')" ]; then
  freqtrade install-ui
fi

exec freqtrade webserver --config user_data/config.json
