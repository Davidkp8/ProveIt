#!/usr/bin/env bash
# Compile LaTeX, or turn PDF pages into images, inside a TeX Live container.
#   latex.sh build [--engine pdf|xe|lua] [--root DIR] file.tex
#   latex.sh pages file.pdf FIRST LAST
# The project is mounted read-only and the container has no network. Auxiliary files go to a
# new temporary folder; "build" copies only the PDF next to the .tex, replacing the old one.
# It never downloads an image. Set LATEX_IMAGE to use another one.
set -euo pipefail

IMAGE="${LATEX_IMAGE:-texlive/texlive:latest-medium}"
usage() { sed -n '2,4p' "$0" >&2; exit 2; }
die() { echo "error: $*" >&2; exit 1; }
# Docker on Windows needs C:/... paths; elsewhere the path is already right.
host() { if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1"; else printf '%s' "$1"; fi; }
absdir() { (cd "$1" && pwd -P); }

check_docker() {
  command -v docker >/dev/null 2>&1 || die "docker is not installed"
  docker info >/dev/null 2>&1 || die "docker is not running"
  docker image inspect "$IMAGE" >/dev/null 2>&1 ||
    die "image $IMAGE is not on this machine; ask before running: docker pull $IMAGE (several GB)"
}

# run SOURCE_DIR OUT_DIR WORKDIR COMMAND...
run() {
  local src="$1" out="$2" work="$3"; shift 3
  local user=()
  [ "$(uname -s)" = Linux ] && user=(--user "$(id -u):$(id -g)")
  MSYS_NO_PATHCONV=1 MSYS2_ARG_CONV_EXCL='*' docker run --rm --network none ${user[@]+"${user[@]}"} \
    -e HOME=/tmp -e max_print_line=1000 \
    -v "$(host "$src"):/src:ro" -v "$(host "$out"):/out" -w "$work" "$IMAGE" "$@"
}

[ $# -ge 1 ] || usage
command="$1"; shift
case "$command" in
  build)
    engine=pdf root=""
    while [ $# -gt 1 ]; do
      case "$1" in
        --engine) engine="$2"; shift 2 ;;
        --root) root="$2"; shift 2 ;;
        *) usage ;;
      esac
    done
    [ $# -eq 1 ] || usage
    case "$engine" in pdf) flag=-pdf ;; xe) flag=-pdfxe ;; lua) flag=-pdflua ;; *) usage ;; esac
    tex="$1"
    [ -f "$tex" ] || die "no such file: $tex"
    dir="$(absdir "$(dirname "$tex")")"
    root="$(absdir "${root:-$dir}")"
    case "$dir/" in "$root/"*) ;; *) die "$tex is not inside $root" ;; esac
    sub="${dir#"$root"}"
    name="$(basename "$tex" .tex)"
    check_docker
    out="$(mktemp -d)"
    # TeX does not create subfolders in the output folder, and \include needs them.
    (cd "$dir" && find . -type d -not -path '*/.*') | (cd "$out" && while IFS= read -r d; do mkdir -p "$d"; done)
    status=0
    run "$root" "$out" "/src$sub" latexmk "$flag" -interaction=nonstopmode -halt-on-error \
      -file-line-error -outdir=/out "$name.tex" >"$out/latexmk.txt" 2>&1 || status=$?
    echo "log: $out/$name.log"
    if [ -f "$out/$name.log" ]; then
      echo "--- errors"
      grep -nE -A3 '^!|^[^ ]+:[0-9]+: ' "$out/$name.log" | head -20 || true
      echo "--- warnings (first 30)"
      grep -nE 'Warning|^Overfull|Missing character' "$out/$name.log" | head -30 || true
      if [ -f "$out/$name.blg" ]; then
        echo "--- bibliography"
        grep -E 'WARN|ERROR|Warning--|error message' "$out/$name.blg" | head -10 || true
      fi
    fi
    if [ "$status" -ne 0 ]; then
      echo "--- last lines of latexmk"; tail -15 "$out/latexmk.txt"
      die "the build failed; the PDF next to the .tex was not touched"
    fi
    cp "$out/$name.pdf" "$dir/$name.pdf"
    grep 'Output written' "$out/$name.log" | sed 's/.*(/pages and size: /; s/).*//'
    echo "pdf: $dir/$name.pdf"
    ;;
  pages)
    [ $# -eq 3 ] || usage
    [ -f "$1" ] || die "no such file: $1"
    case "$2$3" in *[!0-9]*) usage ;; esac
    dir="$(absdir "$(dirname "$1")")"
    check_docker
    out="$(mktemp -d)"
    run "$dir" "$out" /src gs -q -dNOPAUSE -dBATCH -dSAFER -sDEVICE=png16m -r110 \
      "-dFirstPage=$2" "-dLastPage=$3" -sOutputFile=/out/image-%03d.png "$(basename "$1")"
    echo "images, in page order from page $2:"
    for image in "$out"/*.png; do host "$image"; echo; done
    ;;
  *) usage ;;
esac
