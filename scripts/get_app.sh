#!/usr/bin/env bash
# Downloads the app under test (Sauce Labs My Demo App) and checks that it is the expected file.
set -euo pipefail
url=https://github.com/saucelabs/my-demo-app-android/releases/download/2.3.0/mda-2.3.0-27.apk
sha=bd3a3d6f2d50e076b2701ed2cc6a0ca82157b40a7033cf5be9f5d084b6591ec8
curl -fsSL --retry 3 -o app.apk "$url"
echo "$sha  app.apk" | sha256sum --check
