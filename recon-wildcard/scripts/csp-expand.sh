#!/usr/bin/env bash
# csp-expand.sh — harvest new in-scope subdomains from CSP headers of live hosts.
#
# Passive DNS cannot see hosts that only the application names. This pass reads
# the live hosts already discovered, fetches their response headers, extracts
# every host named by Content-Security-Policy, diffs the in-scope names against
# state/<domain>/seen.txt, and pushes only the new names into httpx.
#
#   csp-expand.sh --target 3hk --domain three.com.hk
#   csp-expand.sh --target 3hk --domain three.com.hk --limit 300 --threads 10
#   csp-expand.sh --target 3hk --domain three.com.hk --input live/httpx.txt
#
# Input defaults to artifacts/recon/live/httpx.jsonl, then live/httpx.txt, then
# passive/<domain>.txt. New in-scope hosts are tagged source=csp in
# state/<domain>/summary.tsv and sent to hx-append.sh.
#
# Third-party CSP hosts are written to passive/<domain>/csp-thirdparty.txt for
# manual review. They are not tested: discovery is not authorization.

set -euo pipefail

SELF_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../../recon/scripts/lib.sh
source "$SELF_DIR/../../recon/scripts/lib.sh"

TARGET="" DOMAIN="" INPUT="" LIMIT=200 THREADS=10 TIMEOUT=10 RATE=200 HTTP=1

while (( $# )); do
  case "$1" in
    --target)   TARGET="${2:-}"; shift 2 ;;
    --domain)   DOMAIN="${2:-}"; shift 2 ;;
    --input)    INPUT="${2:-}"; shift 2 ;;
    --limit)    LIMIT="${2:-}"; shift 2 ;;
    --threads)  THREADS="${2:-}"; shift 2 ;;
    --timeout)  TIMEOUT="${2:-}"; shift 2 ;;
    --rate)     RATE="${2:-}"; shift 2 ;;
    --no-http)  HTTP=0; shift ;;
    -h|--help)  sed -n '2,22p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *)          recon_die "unknown argument: $1" ;;
  esac
done

[[ -n "$TARGET" ]] || recon_die "--target is required"
[[ -n "$DOMAIN" ]] || recon_die "--domain is required"
recon_need_target "$TARGET"
recon_ensure_layout "$TARGET"

D="${DOMAIN,,}"; D="${D#\*.}"; D="${D%.}"
[[ "$D" == *.* ]] || recon_die "not a registrable domain: $D"

DIR="$(recon_dir "$TARGET")"
PD="$DIR/passive/$D"
SD="$DIR/state/$D"
SEEN="$SD/seen.txt"
SUMMARY="$SD/summary.tsv"
HDR_DIR="$DIR/csp/$D"
mkdir -p "$PD" "$SD/batches" "$HDR_DIR"
touch "$SEEN"
[[ -f "$SUMMARY" ]] || printf 'run\tsource\traw\tnew\n' > "$SUMMARY"

if [[ -z "$INPUT" ]]; then
  if [[ -f "$DIR/live/httpx.jsonl" ]]; then
    INPUT="$DIR/live/httpx.jsonl"
  elif [[ -f "$DIR/live/httpx.txt" ]]; then
    INPUT="$DIR/live/httpx.txt"
  else
    INPUT="$DIR/passive/$D.txt"
  fi
fi
[[ -f "$INPUT" ]] || recon_die "input not found: $INPUT"

RUN="$(recon_stamp)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# Extract a host from httpx JSONL, hx one-liners, or a plain host list.
case "$INPUT" in
  *.jsonl)
    recon_have jq || recon_die "jq is required for JSONL input"
    jq -r '(.host // .input // empty)' "$INPUT" ;;
  *)
    awk '{print $1}' "$INPUT" ;;
esac | recon_norm_hosts "$D" | head -n "$LIMIT" > "$TMP/hosts.txt"

HOST_COUNT=$(grep -c '' "$TMP/hosts.txt" || true)
if (( HOST_COUNT == 0 )); then
  recon_warn "no live in-scope hosts in $INPUT — nothing to expand"
  exit 0
fi
recon_log "csp: fetching headers from $HOST_COUNT host(s), $THREADS at a time"

fetch_one() { # host
  local host="$1" hdr="$HDR_DIR/$1.headers.txt"
  : > "$hdr"
  if ! curl -sSLk --max-time "$TIMEOUT" -A "recon-skill-csp/1.0" \
      -D "$hdr" -o /dev/null "https://$host/" 2>/dev/null; then
    curl -sSLk --max-time "$TIMEOUT" -A "recon-skill-csp/1.0" \
      -D "$hdr" -o /dev/null "http://$host/" 2>/dev/null || true
  fi
  [[ -s "$hdr" ]] || rm -f "$hdr"
}

running=0
while IFS= read -r host; do
  fetch_one "$host" &
  running=$((running + 1))
  if (( running >= THREADS )); then
    wait -n || true
    running=$((running - 1))
  fi
done < "$TMP/hosts.txt"
wait || true

HEADER_FILES=()
while IFS= read -r host; do
  hdr="$HDR_DIR/$host.headers.txt"
  [[ -s "$hdr" ]] && HEADER_FILES+=("$hdr")
done < "$TMP/hosts.txt"
if (( ${#HEADER_FILES[@]} == 0 )); then
  recon_warn "no response headers captured — CSP expansion skipped"
  exit 0
fi
recon_log "csp: parsing ${#HEADER_FILES[@]} header file(s)"

HEADER_ARGS=()
for hdr in "${HEADER_FILES[@]}"; do
  HEADER_ARGS+=(--headers "$hdr")
done

python3 "$SELF_DIR/../../js-security-analysis/scripts/extract_csp_hosts.py" \
  --domain "$D" --out "$TMP/csp.jsonl" --quiet "${HEADER_ARGS[@]}" \
  || recon_warn "CSP extraction failed"

if [[ ! -s "$TMP/csp.jsonl" ]]; then
  recon_warn "no CSP hosts extracted"
  exit 0
fi

recon_have jq || recon_die "jq is required to read CSP results"
jq -r 'select(.in_scope) | .host' "$TMP/csp.jsonl" | recon_norm_hosts "$D" | sort -u > "$TMP/csp-scope.txt"
jq -r 'select(.in_scope | not) | .host' "$TMP/csp.jsonl" | sort -u > "$PD/csp-thirdparty.txt"
cp "$TMP/csp-scope.txt" "$PD/csp.txt"

last_seq=$(find "$SD/batches" -maxdepth 1 -type f -name '*.new.txt' -printf '%f\n' 2>/dev/null \
  | sed -E 's/^([0-9]+)-.*/\1/' | sort -n | tail -1)
BATCH_SEQ=$(( ${last_seq:-0} + 1 ))
batch="$(printf '%s/batches/%02d-csp.new.txt' "$SD" "$BATCH_SEQ")"
comm -23 "$TMP/csp-scope.txt" <(LC_ALL=C sort -u "$SEEN") > "$batch"
LC_ALL=C sort -u -o "$batch" "$batch"

RAW_COUNT=$(grep -c '' "$TMP/csp-scope.txt" || true)
NEW_COUNT=$(grep -c '' "$batch" || true)
THIRD_COUNT=$(grep -c '' "$PD/csp-thirdparty.txt" || true)

{
  cat "$SEEN"
  cat "$TMP/csp-scope.txt"
} | sed '/^[[:space:]]*$/d' | LC_ALL=C sort -u > "$SEEN.tmp"
mv "$SEEN.tmp" "$SEEN"
cp "$SEEN" "$DIR/passive/$D.txt"
printf '%s\tcsp\t%s\t%s\n' "$RUN" "$RAW_COUNT" "$NEW_COUNT" >> "$SUMMARY"

recon_log "csp: $RAW_COUNT in-scope host(s), $NEW_COUNT new, $THIRD_COUNT third-party lead(s)"
if (( NEW_COUNT > 0 && HTTP )); then
  "$SELF_DIR/../../recon/scripts/hx-append.sh" \
    --target "$TARGET" --input "$batch" --tag csp \
    --rate "$RATE" --threads "$THREADS" --timeout "$TIMEOUT"
fi

printf 'source\traw\tnew\n'
printf 'csp\t%s\t%s\n' "$RAW_COUNT" "$NEW_COUNT"
