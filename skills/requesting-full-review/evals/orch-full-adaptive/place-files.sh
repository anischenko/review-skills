#!/usr/bin/env bash
# Builds the case repository in the current (empty) directory.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
g() { git -c user.name=eval -c user.email=eval@example.invalid "$@"; }

cp -R "$here/files/base/." .
git init -q
g add -A
g commit -qm "Initial version"

cp -R "$here/files/change/." .
if [ -f "$here/files/deleted.txt" ]; then
  while IFS= read -r path; do
    [ -n "$path" ] && rm -rf -- "$path"
  done < "$here/files/deleted.txt"
fi
g add -A
g commit -qm "Add tier multipliers and large-order bonus to loyalty points"
