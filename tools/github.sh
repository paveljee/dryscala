#!/usr/bin/env bash
# Explicit, human-invoked administration. CI never calls this helper.
set -euo pipefail
unset CDPATH
cd "$(dirname "${BASH_SOURCE[0]}")/.."
repo=paveljee/dryscala
api="repos/$repo"
fail() { printf '%s\n' "$*" >&2; exit 1; }
case "${1:-}" in
  create|configure|protect|pr) ;;
  *) fail "Usage: bash tools/github.sh {create|configure|protect|pr}" ;;
esac
[[ $# == 1 ]] || fail 'Unexpected arguments'
[[ $(git rev-parse --show-toplevel) == "$(pwd -P)" ]] || fail 'Run from a DryScala Git checkout.'
export GH_HOST=github.com
[[ $(gh api user --jq .login) == paveljee ]] || fail 'Sign in to GitHub as paveljee first.'
changes=$(git status --porcelain)
[[ -z $changes ]] || fail 'Commit or stash local changes first.'
branch=$(git branch --show-current)
if [[ $1 == create ]]; then
  [[ $branch == main ]] || fail 'Create the repository from main.'
  [[ -z $(git remote) ]] || fail 'This checkout already has remotes. For an empty GitHub repository use configure.'
  gh repo create "$repo" --public --source=. --remote=origin \
    --description "A local-first Scala compiler plugin that spots opportunities to reuse existing code."
fi
case "$(git remote get-url origin)" in
  "https://github.com/$repo"|"https://github.com/$repo.git"|"git@github.com:$repo.git"|"git@github.com:$repo") ;;
  *) fail 'Unexpected origin. Inspect git remote -v.' ;;
esac
case "$1" in
  create|configure)
    [[ $branch == main ]] || fail 'Configure the new repository from main.'
    refs=$(git ls-remote --refs origin)
    [[ -z $refs ]] || fail 'Use an empty remote for initial setup.'
    [[ $(gh api "$api/actions/permissions" --jq .enabled) == true ]] || fail 'Enable Actions on GitHub, then run configure again.'
    gh api --method PUT "$api/immutable-releases" --silent
    gh api --method PUT "$api/private-vulnerability-reporting" --silent
    gh repo edit "$repo" --enable-squash-merge --delete-branch-on-merge \
      --add-topic scala --add-topic scala3 --add-topic compiler-plugin --add-topic static-analysis
    echo 'Ready. Review git ls-files, then run git push -u origin main.'
    ;;
  protect)
    [[ $branch == main ]] || fail 'Switch to main before protecting the repository.'
    [[ $(gh api "$api" --jq .default_branch) == main ]] || fail 'Set main as the default branch.'
    checks=$(gh api "$api/commits/main/check-runs?per_page=100" \
      --jq '[.check_runs[] | select(.name=="Verify" and .app.slug=="github-actions" and .conclusion=="success")][0].app.id')
    [[ $checks =~ ^[0-9]+$ ]] || fail 'Wait for the first green Verify check on main.'
    names=$(gh api --paginate "$api/rulesets" --jq '.[].name')
    if grep -Fxq 'DryScala main' <<< "$names"; then
      echo 'DryScala main already exists. Review it in Settings > Rules.'
      exit 0
    fi
    gh api --method POST "$api/rulesets" --input - --silent <<JSON
{
  "name":"DryScala main",
  "target":"branch",
  "enforcement":"active",
  "conditions":{"ref_name":{"include":["refs/heads/main"],"exclude":[]}},
  "rules":[
    {"type":"deletion"},
    {"type":"non_fast_forward"},
    {"type":"pull_request","parameters":{
      "required_approving_review_count":0,"dismiss_stale_reviews_on_push":true,
      "require_code_owner_review":false,"require_last_push_approval":false,
      "required_review_thread_resolution":true}},
    {"type":"required_status_checks","parameters":{
      "strict_required_status_checks_policy":true,
      "required_status_checks":[{"context":"Verify","integration_id":$checks}]}}
  ]
}
JSON
    echo 'Main requires a pull request and a successful Verify check.'
    ;;
  pr)
    version=$(./dev version-check)
    [[ $branch == "release/v$version" ]] || fail "Use branch release/v$version."
    git push -u origin "$branch"
    gh pr create --repo "$repo" --base main --head "$branch" \
      --title "Release v$version" --body "Review the release notes, compiler behavior and CI result for v$version."
    ;;
esac
