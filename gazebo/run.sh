#!/usr/bin/env bash
set -eo pipefail
script_dir=$(cd "$(dirname "$0")" && pwd)
mode=${1:---demo}
case "$mode" in
  --demo|--check|--yolo|--strict) ;;
  *) echo 'Usage: bash run.sh [--demo|--check|--yolo|--strict]'; exit 2;;
esac
# Resolve user input relative to the calling directory, before changing to gazebo/.
if [[ "$mode" == --yolo || "$mode" == --strict ]] && [[ -n "${SORTIFY_MODEL:-}" ]]; then
  if [[ "$SORTIFY_MODEL" != /* ]]; then export SORTIFY_MODEL="$PWD/$SORTIFY_MODEL"; fi
  if [[ ! -f "$SORTIFY_MODEL" || ! -r "$SORTIFY_MODEL" ]]; then
    echo "Cannot read ONNX model: $SORTIFY_MODEL" >&2
    exit 1
  fi
fi
cd "$script_dir"
unset SORTIFY_CAMERA SORTIFY_CHECK STRICT
if ! command -v gzserver >/dev/null || ! command -v cmake >/dev/null || ! command -v g++ >/dev/null || ! pkg-config --exists gazebo; then
  . /etc/os-release
  if [[ "$ID:$VERSION_ID" != ubuntu:22.04 ]]; then
    echo 'Please use Ubuntu 22.04 with Gazebo Classic 11.'; exit 1
  fi
  sudo apt-get update
  sudo apt-get install -y gazebo libgazebo-dev cmake g++ pkg-config python3
fi
if [[ "$mode" != --check && -z "$DISPLAY" && -z "$WAYLAND_DISPLAY" ]]; then
  echo 'No desktop display. Enable WSLg or run bash run.sh --check.'; exit 1
fi
cmake -S . -B build
cmake --build build -j1
SORTIFY_RUN=$(mktemp -d)
export SORTIFY_RUN
server=
detector=
export GAZEBO_PLUGIN_PATH="$PWD/build:${GAZEBO_PLUGIN_PATH:-}"
export GAZEBO_MODEL_DATABASE_URI=""
export GAZEBO_MASTER_URI="http://127.0.0.1:$(python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1])')"
cleanup(){
  for pid in "$server" "$detector"; do
    if [[ -n "$pid" ]]; then kill "$pid" 2>/dev/null || true; wait "$pid" || true; fi
  done
  rm -rf -- "$SORTIFY_RUN"
}
trap cleanup EXIT
trap 'exit 130' INT TERM
if [[ "$mode" == --yolo || "$mode" == --strict ]]; then
  py=build/env/bin/python
  if [[ ! -x "$py" ]] || ! "$py" -m pip --version >/dev/null 2>&1; then
    if ! python3 -c 'import ensurepip' 2>/dev/null; then
      echo 'Refreshing Ubuntu package lists for Python venv...'
      sudo apt-get -o Acquire::Retries=3 update
      sudo apt-get install -y python3-venv
    fi
    python3 -m venv build/env
    "$py" -m pip --version
  fi
  "$py" -c 'import PIL, numpy, onnxruntime' 2>/dev/null ||
    "$py" -m pip install 'numpy<2' 'onnxruntime==1.20.1' 'pillow>=10'
  export SORTIFY_CAMERA=1
  if [[ "$mode" == --strict ]]; then export STRICT=1; fi
  "$py" -u vision.py &
  detector=$!
  until [[ -e "$SORTIFY_RUN/ready" ]]; do
    kill -0 "$detector" 2>/dev/null || { echo 'Detector failed to start'; exit 1; }
    sleep .2
  done
  python3 world.py --camera > "$SORTIFY_RUN/demo.world"
else
  python3 world.py > "$SORTIFY_RUN/demo.world"
fi
if [[ "$mode" == --check ]]; then
  export SORTIFY_CHECK=1
  gzserver --verbose "$SORTIFY_RUN/demo.world" &
  server=$!
  for i in {1..90}; do
    kill -0 "$server" || exit 1
    if [[ -s "$SORTIFY_RUN/result" ]]; then
      count=$(cat "$SORTIFY_RUN/result")
      echo "$count / 4 correct landings"
      [[ "$count" == 4 ]] && exit 0
      exit 1
    fi
    sleep 1
  done
  echo "Timed out waiting for Gazebo"; exit 1
else
  gazebo --verbose "$SORTIFY_RUN/demo.world"
fi
