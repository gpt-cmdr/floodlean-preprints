#!/usr/bin/env bash
# Install bubblewrap and the exact Lean toolchain on a GitHub-hosted Linux runner.
#   bash tools/ci_install_lean.sh <repository root>
set -euo pipefail
LEAN_VERSION=4.36.0
LEAN_SHA256=2b7ab1ed8b92d2e6abfaf41344823b510064dbc9c0260cac73eb496ab2dea6eb

test "$(cat "$1/lean/lean-toolchain")" = "leanprover/lean4:v$LEAN_VERSION"
sudo apt-get update -qq
sudo apt-get install -y -qq --no-install-recommends bubblewrap zstd
# Ubuntu 24.04 blocks unprivileged sandboxes by default; allow this one program.
printf 'abi <abi/4.0>,\ninclude <tunables/global>\nprofile bwrap /usr/bin/bwrap flags=(unconfined) {\n  userns,\n}\n' | sudo tee /etc/apparmor.d/bwrap >/dev/null
sudo apparmor_parser -r /etc/apparmor.d/bwrap

cd "$RUNNER_TEMP"
curl -fsSL --retry 3 -o lean.tar.zst "https://github.com/leanprover/lean4/releases/download/v$LEAN_VERSION/lean-$LEAN_VERSION-linux.tar.zst"
echo "$LEAN_SHA256  lean.tar.zst" | sha256sum -c -
tar --zstd -xf lean.tar.zst
rm lean.tar.zst
echo "LEAN_HOME=$RUNNER_TEMP/lean-$LEAN_VERSION-linux" >> "$GITHUB_ENV"
echo "$RUNNER_TEMP/lean-$LEAN_VERSION-linux/bin" >> "$GITHUB_PATH"
