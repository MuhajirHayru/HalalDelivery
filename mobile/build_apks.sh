#!/usr/bin/env bash
# Build TEST APKs of the customer and driver apps for real phones.
#
#   ./build_apks.sh                      # debug packages, both apps (large, see below)
#   ./build_apks.sh --release            # small release packages, both apps
#   ./build_apks.sh [--release] driver_app   # a single app
#
# A debug package (~175 MB) carries the debugger's copy of the app code and the
# engine for three CPU types. A release package is split per CPU type and is a
# fraction of that; install the arm64-v8a one on any modern phone.
#
# Each app reads its backend address from its own .env file (API_BASE_URL).
# After installing, the phone only needs to be on a network that reaches this PC.
set -uo pipefail
cd "$(dirname "$0")"

mode=debug
if [ "${1:-}" = "--release" ]; then
  mode=release
  shift
fi

# Android Studio's bundled Java is not on PATH by default.
export JAVA_HOME="${JAVA_HOME:-/opt/android-studio/jbr}"
export ANDROID_HOME="${ANDROID_HOME:-$HOME/Android/Sdk}"
export PATH="$JAVA_HOME/bin:$PATH"

# Keep the build small on a low-memory PC and leave nothing running afterwards.
# (The project's gradle.properties asks for an 8G heap, which is too much here.)
#  - no persistent Gradle daemon: the build JVM exits when the build is done
#  - the build JVM gets a capped heap (org.gradle.jvmargs overrides gradle.properties)
#  - the Kotlin compiler runs inside it rather than as a second process
export GRADLE_OPTS="-Xmx2048m -XX:MaxMetaspaceSize=512m \
  -Dorg.gradle.jvmargs=-Xmx2048m\ -XX:MaxMetaspaceSize=512m \
  -Dorg.gradle.daemon=false -Dorg.gradle.workers.max=2 \
  -Dorg.gradle.project.kotlin.compiler.execution.strategy=in-process \
  -Dorg.gradle.project.kotlin.daemon.jvmargs=-Xmx512m"

stop_build_processes() {
  # Belt and braces: end any Gradle/Kotlin build process this script may have left.
  (cd "$1/android" && ./gradlew --stop >/dev/null 2>&1)
  for pid in $(ps -eo pid=,comm=,args= | awk '$2=="java" && (/GradleDaemon/ || /KotlinCompileDaemon/) {print $1}'); do
    kill "$pid" 2>/dev/null
  done
}

apps=("$@")
[ ${#apps[@]} -eq 0 ] && apps=(customer_app driver_app)

status=0
for app in "${apps[@]}"; do
  [ -f "$app/.env" ] || { echo "$app/.env is missing (copy .env.example and set API_BASE_URL)"; exit 1; }
  if [ "$mode" = release ]; then
    echo "==> Building $app (release, one package per CPU type) for backend $(grep -E '^API_BASE_URL=' "$app/.env" | cut -d= -f2-)"
    (cd "$app" && flutter build apk --release --split-per-abi --target-platform android-arm64,android-arm \
        --split-debug-info=build/symbols --dart-define-from-file=.env) || status=$?
  else
    echo "==> Building $app (debug) for backend $(grep -E '^API_BASE_URL=' "$app/.env" | cut -d= -f2-)"
    (cd "$app" && flutter build apk --debug --dart-define-from-file=.env) || status=$?
  fi
  stop_build_processes "$app"
  if [ $status -ne 0 ]; then
    echo "    BUILD FAILED for $app (see the messages above)."
    exit $status
  fi
  for apk in "$app"/build/app/outputs/flutter-apk/app-*"$mode".apk; do
    echo "    APK: $PWD/$apk ($(du -m "$apk" | cut -f1) MB)"
  done
done

echo
echo "Install on a phone connected by USB (enable USB debugging):"
echo "  \$ANDROID_HOME/platform-tools/adb install -r <APK path above>"
echo "or copy the APK files to the phones and open them."
