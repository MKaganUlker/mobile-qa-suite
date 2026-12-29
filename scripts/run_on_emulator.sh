#!/usr/bin/env bash
# Started by CI once the emulator has booted: Appium in the background, then the scenarios.
set -euo pipefail
npx appium --log appium.log --log-level info >/dev/null 2>&1 &
curl -fs --retry 30 --retry-delay 1 --retry-all-errors http://127.0.0.1:4723/status >/dev/null
pytest -v --junitxml=evidence/results.xml "$@"
