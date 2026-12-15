#!/usr/bin/env bash
# Build and start the app and its nginx proxy. The launcher prepares PostgreSQL.
set -euo pipefail
cd "$(dirname "$0")/.."
docker compose -f docker-micro.yml up --build --detach

url=http://127.0.0.1:8020/polls/
deadline=$((SECONDS + 60))
while ((SECONDS < deadline)); do
    if page=$(curl --noproxy '*' --fail --silent --max-time 3 "$url") &&
        [[ "$page" == *'Which season do you prefer?'* ]]; then
        printf 'Polls are ready at %s\n' "$url"
        exit 0
    fi
    sleep 1
done
printf 'Timed out waiting for seeded polls at %s\n' "$url" >&2
exit 1
