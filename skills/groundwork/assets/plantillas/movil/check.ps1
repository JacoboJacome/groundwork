# Corre lo mismo que CI. Uso: ./check.ps1
$ErrorActionPreference = 'Stop'
flutter pub get --enforce-lockfile
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
dart format --output=none --set-exit-if-changed .
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
flutter analyze --no-pub --fatal-infos
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
flutter test --no-pub
exit $LASTEXITCODE
