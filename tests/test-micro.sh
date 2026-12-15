#!/usr/bin/env bash
# Exercise the micro stack on its loopback-only host port.
set -euo pipefail
cd "$(dirname "$0")/.."

compose=(docker compose -f docker-micro.yml -p "polls-smoke-$$")
services=$("${compose[@]}" config --services | sort)
if [[ "$services" != $'vuln-django\nvuln-proxy' ]]; then
    printf 'Expected only the app and nginx services. Found:\n%s\n' "$services" >&2
    exit 1
fi

tmp=$(mktemp -d)
cleanup() {
    status=$?
    "${compose[@]}" down || status=1
    rm -rf "$tmp"
    exit "$status"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

"${compose[@]}" up --build --detach
[[ $("${compose[@]}" port vuln-proxy 8020) == 127.0.0.1:8020 ]]
base=http://127.0.0.1:8020
request=(curl --noproxy '*' --fail --silent --show-error --max-time 3)
deadline=$((SECONDS + 60))
while ((SECONDS < deadline)); do
    if "${request[@]}" "$base/polls/" >"$tmp/polls.html" 2>/dev/null; then
        break
    fi
    sleep 1
done
if ! grep -Fq 'Which season do you prefer?' "$tmp/polls.html"; then
    printf 'Seeded polls did not answer through nginx.\n' >&2
    exit 1
fi
"${request[@]}" "$base/static/admin/css/base.css" >"$tmp/admin.css"
grep -Fq -- '--primary' "$tmp/admin.css"

admin="$base/admin/login/?next=/admin/"
"${request[@]}" -c "$tmp/cookies" "$admin" >"$tmp/login.html"
token=$(sed -n 's/.*name="csrfmiddlewaretoken" value="\([^"]*\)".*/\1/p' "$tmp/login.html")
[[ -n "$token" ]]
"${request[@]}" -b "$tmp/cookies" -c "$tmp/cookies" -e "$admin" \
    -H "Origin: $base" \
    --data-urlencode "csrfmiddlewaretoken=$token" \
    --data-urlencode 'username=admin' --data-urlencode 'password=adminpassword' \
    --data-urlencode 'next=/admin/' "$admin" >"$tmp/login-result.html"
"${request[@]}" -b "$tmp/cookies" "$base/admin/" >"$tmp/admin.html"
grep -Fq 'Site administration' "$tmp/admin.html"
"${request[@]}" -b "$tmp/cookies" "$base/admin/workspaces/survey/" >"$tmp/surveys.html"
grep -Fxq '6 surveys' "$tmp/surveys.html"
grep -Fq 'Community garden' "$tmp/surveys.html"
grep -Fq 'Weekend market' "$tmp/surveys.html"
"${request[@]}" -b "$tmp/cookies" "$base/admin/auth/user/?is_superuser__exact=1" >"$tmp/users.html"
grep -Fxq '1 user' "$tmp/users.html"

cluster=$("${compose[@]}" exec -T vuln-django sh -ec '
    for pidfile in /tmp/polls-lab-*/postmaster.pid; do
        uid=$(awk "/^Uid:/ { print \$2 }" /proc/1/status)
        test "$uid" -eq 0
        pid=$(head -n 1 "$pidfile")
        uid=$(awk "/^Uid:/ { print \$2 }" "/proc/$pid/status")
        test "$uid" -gt 0
        dirname "$pidfile"
    done
')
container=$("${compose[@]}" ps -q vuln-django)
"${compose[@]}" stop vuln-django
[[ $(docker inspect -f '{{.State.ExitCode}}' "$container") == 143 ]]
docker cp "$container:/tmp/." "$tmp/stopped-tmp"
[[ ! -e "$tmp/stopped-tmp/${cluster##*/}" ]]
if compgen -G "$tmp/stopped-tmp/polls-socket-*" >/dev/null; then
    printf 'Launcher socket directory remains after shutdown.\n' >&2
    exit 1
fi
printf 'Micro smoke passed, including nginx, admin and Postgres cleanup.\n'
