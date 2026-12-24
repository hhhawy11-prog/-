# Build an unsigned IPA from Windows via GitHub Actions is not supported here.
# This helper is intentionally a reminder, not a fake build script.
Write-Host "iOS builds need macOS + Xcode."
Write-Host "On a Mac run: bash scripts/build-unsigned-ipa.sh"
Write-Host "Or push this project to GitHub and run the 'Build iOS IPA' workflow."
Write-Host "Then download MonoCalendar-unsigned.ipa from the workflow artifacts."
