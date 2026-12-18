#!/usr/bin/env bash
# Exercise preflight checks without installing packages or launching Gazebo.
set -eo pipefail
run="$(cd "$(dirname "$0")" && pwd)/run.sh"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
for mode in --yolo --strict; do
  if SORTIFY_MODEL="missing file.onnx" bash "$run" "$mode" >log 2>&1; then exit 1; fi
  grep -F "Cannot read ONNX model: $PWD/missing file.onnx" log
done
if bash "$run" --typo >log 2>&1; then exit 1; fi
grep -F 'Usage:' log
