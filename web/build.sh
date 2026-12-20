#!/usr/bin/env bash
set -Eeuo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
python3 scripts/install-hugo.py
task_base='https://mrkarirai.web.id/'
if [[ ${CF_PAGES:-0} == 1 && ${CF_PAGES_BRANCH:-main} != main ]]; then
  task_base="${CF_PAGES_URL:?Preview URL required}/"
fi
.tools/hugo --gc --minify --cleanDestinationDir --baseURL "$task_base"
python3 scripts/check-site.py
python3 scripts/shortcuts.py
