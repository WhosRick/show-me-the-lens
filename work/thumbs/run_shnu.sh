#!/usr/bin/env bash
# Use from a review worktree. Does not install dependencies, edit old caches, or publish.
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(cd -- "$here/../.." && pwd)
cd "$root"
py=${PYTHON:-python3}
cache=${SMTL_CACHE_DIR:-"$HOME/汇总网站/review_outputs/mast_cache_qso"}
out=${SMTL_OUT:-"$root/review_outputs/generated_thumbnails"}
mode=offline
args=()
if [[ ${1:-} == --remote ]]; then mode=public-range;args+=(--remote);shift;fi
if [[ ${1:-} == -- ]]; then shift;fi
if [[ ! -d "$cache" && $mode == offline ]]; then
  printf 'Existing FITS cache not found: %s\nSet SMTL_CACHE_DIR to the actual shared path or use --remote for public FITS byte ranges.\n' "$cache" >&2
  exit 2
fi
printf 'Site copy: %s\nFITS cache (read-only): %s\nOutput: %s\nMode: %s\n' "$root" "$cache" "$out" "$mode"
export OPENBLAS_NUM_THREADS=${SMTL_BLAS_THREADS:-1}
"$py" -c 'import numpy, scipy, astropy, PIL'
"$py" work/lens_thumbnails.py --manifest work/thumbs/manifest.json --cache-dir "$cache" --jobs "${SMTL_JOBS:-2}" --out "$out" "${args[@]}" "$@"
