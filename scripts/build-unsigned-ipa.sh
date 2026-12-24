#!/usr/bin/env bash
# Build an unsigned IPA on macOS with Xcode installed.
# Usage: bash scripts/build-unsigned-ipa.sh [derivedDataPath]
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

DERIVED="${1:-build}"

xcodebuild build \
  -project MonoCalendar.xcodeproj \
  -scheme MonoCalendar \
  -configuration Release \
  -sdk iphoneos \
  -destination 'generic/platform=iOS' \
  -derivedDataPath "$DERIVED" \
  CODE_SIGNING_ALLOWED=NO \
  CODE_SIGNING_REQUIRED=NO \
  CODE_SIGN_IDENTITY="" \
  DEVELOPMENT_TEAM=""

APP_PATH="$DERIVED/Build/Products/Release-iphoneos/MonoCalendar.app"
if [[ ! -d "$APP_PATH" ]]; then
  echo "Build product not found: $APP_PATH" >&2
  exit 1
fi

rm -rf Payload MonoCalendar-unsigned.ipa
mkdir Payload
cp -R "$APP_PATH" Payload/
zip -qry MonoCalendar-unsigned.ipa Payload
rm -rf Payload

echo
echo "Created: $ROOT/MonoCalendar-unsigned.ipa"
echo "Note: this IPA is unsigned. To install on a normal iPhone, sign it with your Apple ID / developer certificate."
