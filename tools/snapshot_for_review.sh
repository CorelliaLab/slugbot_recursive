#!/usr/bin/env bash
# Make a read-only snapshot of the repo for one review round, without the score history,
# so fresh reviewers cannot anchor on earlier numbers (see RECURSION.md).
# Usage: tools/snapshot_for_review.sh <dest>   (dest must not exist)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$1"
[ -e "$DEST" ] && { echo "$DEST exists" >&2; exit 1; }
git -C "$ROOT" worktree list >/dev/null
git clone -q --no-hardlinks "$ROOT" "$DEST"
cd "$DEST"
git rev-parse --short HEAD > /tmp/.snapshot_hash
# review pages carry scores and earlier reviews; reviewers read the Markdown reviews instead
rm -f SCORES.md reviews/scores.json reviews/iter_*/SCORECARD.md reviews/iter_*/SELF_REVIEW.md site/review.html site/v1-review.html
# strip rubric tables from earlier reviews (keep the prose)
for f in reviews/iter_*/0*.md; do
  [ -f "$f" ] || continue
  python3 - "$f" <<'EOF'
import re, sys
p = sys.argv[1]; t = open(p).read()
t = re.split(r"^## (Rubric scores|Final score vector)", t, flags=re.M)[0].rstrip() + "\n"
t = "\n".join(l for l in t.splitlines() if "roll-up" not in l.lower()) + "\n"  # prose that quotes the score
open(p, "w").write(t)
EOF
done
rm -rf .git
chmod -R a-w .
echo "snapshot $(cat /tmp/.snapshot_hash) at $DEST"
