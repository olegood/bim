# GitHub CLI Tag Taxonomy

Tag taxonomy for the GitHub CLI (`gh`), following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::gh` — all GitHub CLI knowledge lives under this single root.
Search with `tag:topic::gh*` to find every card in the ecosystem.

**Scope:** The GitHub CLI as a tool: how it authenticates and picks a host and a repository, its configuration, and
its command groups — repositories, pull requests, issues, labels, Projects, discussions, releases, GitHub Actions
workflows and runs, secrets and variables, the REST and GraphQL API through `gh api`, search, gists, keys,
Codespaces, rulesets, extensions, aliases, attestations, and the preview commands for agents, skills, and event
streams — plus output formatting, scripting and CI use, and troubleshooting. GitHub platform features (Actions
workflow syntax, ruleset design, Projects, Copilot itself) are out of scope except as far as a `gh` command drives
them. Git itself lives in `git.md`.

**Version:** gh 2.107.0 (released 2026-12-10). Checked on 2026-12-14 against `gh help reference` and the
commands' long help of gh 2.103.3, the release notes of v2.104.0–v2.107.0, and the manual at
[cli.github.com/manual](https://cli.github.com/manual). Preview commands (`agent-task`, `copilot`, `discussion`,
`event`, `skill`, `issue artifact`, `repo read-file`) change without notice.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Every area stays at `topic::gh::<area>::<leaf>`; the command groups are flat enough that no subtree needs a fourth
level.

**Related files:**

- `git.md` — `topic::git::*` owns Git itself: remotes, push and fetch, credential helpers in general
  (`remote::authentication`), and the fork-and-pull-request workflow as a practice (`workflows::forking`,
  `workflows::pr-etiquette`); this file keeps the `gh` commands that drive them (`gh repo clone`, `fork`, `sync`,
  `gh auth setup-git`, `gh pr checkout`)
- `linux.md` — `topic::linux::jq::*` owns jq syntax; this file keeps gh's `--json`, `--jq`, and `--template` flags
  and the fields they read
- `oauth2.md` — `topic::oauth2::grant::device-code` owns the device authorization grant; this file keeps how
  `gh auth login` uses it
- `kubernetes.md` — `topic::k8s::security::supply-chain` and `compliance::supply-chain` own Sigstore, SLSA, and
  in-toto as concepts; this file keeps `gh attestation` and `gh release verify`

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Installation and Updates](#installation-and-updates)
- [Authentication](#authentication)
- [Configuration](#configuration)
- [Repositories](#repositories)
- [Pull Requests](#pull-requests)
- [Issues](#issues)
- [Labels](#labels)
- [Projects](#projects)
- [Discussions](#discussions)
- [Releases](#releases)
- [GitHub Actions](#github-actions)
- [Secrets and Variables](#secrets-and-variables)
- [API](#api)
- [Search](#search)
- [Browsing and Status](#browsing-and-status)
- [Gists](#gists)
- [SSH and GPG Keys](#ssh-and-gpg-keys)
- [Codespaces](#codespaces)
- [Rulesets](#rulesets)
- [Extensions](#extensions)
- [Aliases](#aliases)
- [Attestations](#attestations)
- [Agents and Copilot](#agents-and-copilot)
- [Agent Skills](#agent-skills)
- [Event Streams](#event-streams)
- [Output Formatting](#output-formatting)
- [Scripting and CI](#scripting-and-ci)
- [Troubleshooting](#troubleshooting)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

The mental model layer. Cards here answer "what is gh" and "which repository and host does a command act on."

```
topic::gh::concepts::what-it-is          # gh: GitHub's official open-source CLI (cli/cli, Go) — pull requests, issues, Actions, and the API from the terminal
topic::gh::concepts::vs-git              # gh talks to the GitHub API, git handles the repository: gh calls git for clone, checkout, and push, never replaces it
topic::gh::concepts::vs-hub              # hub (the older wrapper that extended git) vs gh: gh is a standalone command, not a git alias
topic::gh::concepts::command-shape       # gh <command> <subcommand> [flags]; command groups pr, issue, repo, run; `gh help reference` lists every command and flag
topic::gh::concepts::repo-resolution     # which repo a command targets: -R/--repo, then GH_REPO, then the current clone's remotes and the default from `gh repo set-default`
topic::gh::concepts::repo-flag           # -R/--repo [HOST/]OWNER/REPO: act on another repo without a clone — pr, issue, release, run, secret, and more
topic::gh::concepts::selectors           # a PR or issue argument as number, URL, or branch name; no argument selects the PR of the current branch
topic::gh::concepts::at-me               # @me: the authenticated user in --assignee, --author, --owner; @copilot assigns Copilot or requests its review
topic::gh::concepts::hosts               # github.com, GitHub Enterprise Server, and GHE.com (*.ghe.com): a separate login per host; --hostname, GH_HOST
topic::gh::concepts::interactive         # prompts appear only on a TTY; piped or with prompting disabled, a missing required flag is an error instead
topic::gh::concepts::web-flag            # -w/--web on most commands opens the same thing in the browser instead of printing it: gh pr view -w, gh issue create -w
topic::gh::concepts::confirmations       # destructive commands confirm on a TTY; --yes (or -y) skips the prompt: repo delete, release delete, gist delete, label delete
topic::gh::concepts::preview             # preview commands (agent-task, copilot, discussion, event, skill, issue artifact, repo read-file) may change without notice
```

---

## Installation and Updates

```
topic::gh::install::packages             # brew install gh, winget install GitHub.cli, GitHub's apt and dnf repositories (cli.github.com/packages), release binaries
topic::gh::install::distro-packages      # a distribution's own `gh` package can lag far behind: prefer GitHub's package repository
topic::gh::install::update-notifier      # gh checks for a newer release once every 24 hours and prints a notice on stderr; GH_NO_UPDATE_NOTIFIER turns it off
topic::gh::install::version              # gh --version: the installed version, its date, and the release URL
topic::gh::install::completion           # gh completion -s bash|zsh|fish|powershell: a completion script to source from the shell's rc file
```

---

## Authentication

```
topic::gh::auth::login                   # gh auth login: interactive — host, git protocol, browser or token; -h <host> for GitHub Enterprise Server
topic::gh::auth::web-flow                # -w/--web: the OAuth device flow — a one-time code (-c/--clipboard copies it) entered at github.com/login/device
topic::gh::auth::with-token              # --with-token reads a token on stdin: gh auth login --with-token < token.txt; a classic PAT needs repo, read:org, gist
topic::gh::auth::fine-grained-pat        # fine-grained PATs: set them in GH_TOKEN rather than --with-token; some commands fail (gh run watch needs checks:read)
topic::gh::auth::scopes                  # default scopes repo, read:org, gist; some commands need more: project, delete_repo, codespace, admin:public_key
topic::gh::auth::refresh                 # gh auth refresh -s project / -r <scope> / --reset-scopes: change the token's scopes through a new browser flow
topic::gh::auth::status                  # gh auth status: every host and account, the active one, the token's source and scopes; -a active only, -t show token, --json
topic::gh::auth::token                   # gh auth token [-h host] [-u user]: print the token gh uses, to hand to curl, docker login ghcr.io, or another tool
topic::gh::auth::multi-account           # several accounts on one host: each gh auth login adds one; gh auth switch [-u user] changes the active account
topic::gh::auth::logout                  # gh auth logout -h -u: revokes gh's OAuth token and removes local and git-helper credentials (2.106+); --no-revoke keeps it valid
topic::gh::auth::storage                 # the token goes into the system keyring, or plain text in hosts.yml when no keyring works; --insecure-storage forces plain text
topic::gh::auth::expiring                # --expiring or the expiring_credentials setting: short-lived tokens gh refreshes itself; --no-refresh on status and token
topic::gh::auth::env-tokens              # GH_TOKEN, then GITHUB_TOKEN, for github.com and *.ghe.com; GH_ENTERPRISE_TOKEN, then GITHUB_ENTERPRISE_TOKEN, for GHES; both override a stored login
topic::gh::auth::git-protocol            # -p/--git-protocol https|ssh at login: ssh offers to upload or create a key (--skip-ssh-key); sets git_protocol for the host
topic::gh::auth::setup-git               # gh auth setup-git [-h host]: register gh as git's HTTPS credential helper for every logged-in host, or one
```

---

## Configuration

```
topic::gh::config::get-set               # gh config get|set|list <key>; -h <host> for a per-host value; gh config clear-cache empties the API response cache
topic::gh::config::keys                  # keys: git_protocol, editor, prompt, prefer_editor_prompt, pager, browser, http_unix_socket, clipboard, color_labels, spinner, telemetry
topic::gh::config::files                 # config.yml (settings, aliases) and hosts.yml (accounts) in GH_CONFIG_DIR, else $XDG_CONFIG_HOME/gh, else ~/.config/gh
topic::gh::config::editor                # the editor: GH_EDITOR, GIT_EDITOR, VISUAL, EDITOR in that order, or the editor key; -e/--editor on create, prefer_editor_prompt
topic::gh::config::pager-browser         # GH_PAGER then PAGER, or gh config set pager; GH_BROWSER then BROWSER, or the browser key
topic::gh::config::color                 # NO_COLOR, CLICOLOR=0, CLICOLOR_FORCE, GH_COLOR_LABELS (label hex colors), GLAMOUR_STYLE and GH_MDWIDTH for rendered Markdown
topic::gh::config::telemetry             # the telemetry key or GH_TELEMETRY=false|log; DO_NOT_TRACK=1 also disables it, unless GH_TELEMETRY is set
topic::gh::config::accessibility         # gh help accessibility: accessible_prompter for screen readers, accessible_colors, spinner off (GH_SPINNER_DISABLED)
```

---

## Repositories

```
topic::gh::repo::clone                   # gh repo clone OWNER/REPO [dir] [-- git flags]; REPO alone means one of yours; https or ssh from git_protocol
topic::gh::repo::clone-fork              # cloning a fork adds its parent as the `upstream` remote and makes it the default; -u/--upstream-remote-name, --no-upstream
topic::gh::repo::create                  # gh repo create name --public|--private|--internal; --add-readme, -g gitignore, -l license, -d description, --clone, -t team
topic::gh::repo::create-from-local       # gh repo create --source=. --push --remote=origin: publish an existing local repository
topic::gh::repo::create-template         # gh repo create --template OWNER/REPO (--include-all-branches): start from a template; gh repo edit --template makes one
topic::gh::repo::sha256                  # --hash-algorithm sha256 creates a SHA-256 repository (2.107+, public preview); --source keeps the local object format
topic::gh::repo::fork                    # gh repo fork [repo] --clone --remote: the fork becomes origin and the original upstream; --org, --fork-name, --default-branch-only
topic::gh::repo::sync                    # gh repo sync OWNER/fork: fast-forward the fork's branch from its parent on GitHub; no argument updates the local clone; -b, --source, --force
topic::gh::repo::view                    # gh repo view [repo] (-b branch, -w): description and README; --json fields such as stargazerCount, defaultBranchRef
topic::gh::repo::list                    # gh repo list [owner] -L: --visibility, --source/--fork, --archived/--no-archived, --language, --topic
topic::gh::repo::edit-settings           # gh repo edit: -d, -h homepage, --add-topic/--remove-topic, --default-branch, --enable-issues|wiki|discussions|projects, --allow-forking
topic::gh::repo::edit-merge              # merge settings: --enable-merge-commit|squash-merge|rebase-merge, --enable-auto-merge, --delete-branch-on-merge, --allow-update-branch, --squash-merge-commit-message
topic::gh::repo::visibility              # gh repo edit --visibility public|private|internal: without a prompt it needs --accept-visibility-change-consequences
topic::gh::repo::security-settings       # gh repo edit --enable-advanced-security, --enable-secret-scanning, then --enable-secret-scanning-push-protection
topic::gh::repo::delete                  # gh repo delete OWNER/REPO --yes: needs delete_repo; --yes is ignored without a repo argument; private forks need --accept-cascading-deletion-of-private-forks
topic::gh::repo::archive-rename          # gh repo archive / unarchive (-y); gh repo rename <new-name> renames within the owner — a transfer to another owner is done on github.com
topic::gh::repo::set-default             # gh repo set-default [repo]: which remote's repo gh uses when a clone has several (origin vs upstream); -v view, -u unset
topic::gh::repo::read-file               # gh repo read-file <path> --ref / gh repo read-dir (preview): read a file or list a directory without cloning; -o writes to a path
topic::gh::repo::deploy-key              # gh repo deploy-key add key.pub -t title -w (write access) / list / delete: per-repository SSH keys
topic::gh::repo::autolink                # gh repo autolink create TICKET- https://tracker.example.com/<num> (-n numeric) / list / view / delete
topic::gh::repo::templates               # gh repo gitignore list|view and gh repo license list|view: the templates behind gh repo create -g and -l
```

---

## Pull Requests

```
topic::gh::pr::create                    # gh pr create -t -b / -F body.md / -e editor; -B base, -H head; prints the new PR's URL; alias gh pr new
topic::gh::pr::create-fill               # --fill (commit messages), --fill-first (the first commit), --fill-verbose (messages and bodies); -t and -b override the autofill
topic::gh::pr::create-push               # an unpushed branch prompts where to push and offers to fork; -H/--head skips pushing and forking; <user>:<branch> for a user's fork
topic::gh::pr::create-base               # the base: -B, else the branch's gh-merge-base config (git config branch.<b>.gh-merge-base main), else the default branch
topic::gh::pr::create-metadata           # -r reviewer (a user or org/team), -a @me, -l label, -m milestone, -p project, -d draft, -T template, --no-maintainer-edit
topic::gh::pr::create-dry-run            # --dry-run prints the PR instead of creating it (it may still push); --recover <file> retries a failed create from its saved input
topic::gh::pr::list                      # gh pr list -s open|closed|merged|all, -A author, -a assignee, -l label, -B base, -H head, -d draft, --app; -L default 30
topic::gh::pr::list-search               # gh pr list -S "review-requested:@me status:success": GitHub search syntax within the one repo
topic::gh::pr::view                      # gh pr view [n|url|branch] -c (comments and reviews) -w; piped, --comments prints only the comments and reviews
topic::gh::pr::status                    # gh pr status: the current branch's PR, PRs you created, PRs that request your review; -c adds the merge-conflict status
topic::gh::pr::checkout                  # gh pr checkout 123 (gh co): fetch the head, a fork's too, into a local branch; -b name, --detach, -f resets to the PR's latest
topic::gh::pr::checkout-worktree         # gh pr checkout --worktree <path>: check the PR out into a new git worktree instead of switching branches
topic::gh::pr::diff                      # gh pr diff [n] --name-only / --patch / -e glob (exclude files) / --color; -w opens the Files tab
topic::gh::pr::checks                    # gh pr checks: the PR's CI status; --watch (-i interval, --fail-fast), --required; exit code 8 while checks are pending
topic::gh::pr::review                    # gh pr review -a / -r -b "…" / -c -b "…": approve, request changes, or comment; --attach adds images or video (2.107+)
topic::gh::pr::comment                   # gh pr comment -b / -F / -e / -w; --edit-last (--create-if-none), --delete-last (--yes); --attach image or video
topic::gh::pr::merge                     # gh pr merge -m|-s|-r (merge commit, squash, rebase); -d deletes the local and remote branch; -t subject, -b body, -A author email
topic::gh::pr::auto-merge                # gh pr merge --auto: merge once the requirements pass (the repo must allow auto-merge); --disable-auto turns it off
topic::gh::pr::merge-queue               # a base branch with a merge queue: no strategy flag; checks pending → auto-merge is enabled, checks passed → added to the queue
topic::gh::pr::merge-safety              # --match-head-commit <sha> merges only if the head is still that commit; --admin bypasses unmet requirements and the merge queue
topic::gh::pr::edit                      # gh pr edit -t -b; --add/--remove-reviewer|label|assignee|project, -m / --remove-milestone; -B moves the PR to another base
topic::gh::pr::draft                     # gh pr create -d opens a draft; gh pr ready marks it ready for review, gh pr ready --undo turns it back into a draft
topic::gh::pr::close-reopen              # gh pr close -c "…" -d (delete the branch) / gh pr reopen -c; gh pr lock -r off_topic|resolved|spam|too_heated / unlock
topic::gh::pr::update-branch             # gh pr update-branch: bring a branch that is behind up to date with its base by a merge commit, or --rebase
topic::gh::pr::revert                    # gh pr revert <n>: open a new PR that reverts a merged one; -t, -b, -d draft
topic::gh::pr::issue-link                # Fixes #123 or Closes #123 in the PR body closes the issue on merge; gh issue develop links a branch from the issue's side
```

---

## Issues

```
topic::gh::issue::create                 # gh issue create -t -b / -F / -e; -a @me, -l, -m, -p project, -T template, --type; -w browser; --recover <file>; alias gh issue new
topic::gh::issue::list                   # gh issue list -s open|closed|all, -a, -A, -l, -m, --mention, --type, --app; -S "<search query>"; -L default 30
topic::gh::issue::view                   # gh issue view n -c (comments) -w; --json title,body,labels,state,comments
topic::gh::issue::status                 # gh issue status: issues assigned to you, mentioning you, and opened by you in the current repo
topic::gh::issue::edit                   # gh issue edit 12 34 (several at once): -t -b, --add/--remove-label|assignee|project, -m / --remove-milestone
topic::gh::issue::close                  # gh issue close -r completed|"not planned"|duplicate, --duplicate-of <n>, -c comment; gh issue reopen -c
topic::gh::issue::comment                # gh issue comment n -b / -F / -e / -w; --edit-last (--create-if-none), --delete-last (--yes); --attach
topic::gh::issue::sub-issues             # --parent on create and edit, --add/--remove-sub-issue, --remove-parent: the parent and sub-issue hierarchy
topic::gh::issue::dependencies           # --blocked-by / --blocking on create, --add/--remove-blocked-by|blocking on edit: issue dependencies
topic::gh::issue::types                  # issue types (Bug, Feature, Task, defined per organization): --type on create, edit, and list; --remove-type
topic::gh::issue::develop                # gh issue develop n -n branch -b base -c (check out) / --worktree / -l (list): a branch linked to the issue; -b also becomes the PR's base
topic::gh::issue::transfer               # gh issue transfer n OWNER/other-repo: move an issue to another repository of the same owner
topic::gh::issue::pin-lock               # gh issue pin / unpin; gh issue lock -r off_topic|resolved|spam|too_heated / unlock
topic::gh::issue::delete                 # gh issue delete n --yes: permanent and needs admin rights; closing as "not planned" is the usual alternative
topic::gh::issue::artifact               # gh issue artifact create|list|view|edit|download|delete (preview): documents, plans, and links attached to an issue, with versions
```

---

## Labels

```
topic::gh::label::create                 # gh label create bug -c E99695 -d "…"; -f updates the color and description if the label exists
topic::gh::label::edit-delete            # gh label edit old -n new -c -d (a rename keeps the label on its issues) / gh label delete name --yes
topic::gh::label::list                   # gh label list -S text, --sort created|name, -L; --json name,color,description
topic::gh::label::clone                  # gh label clone OWNER/source-repo: copy labels into the current repo; -f overwrites labels of the same name
```

---

## Projects

GitHub Projects (the current Projects, not the retired classic boards).

```
topic::gh::project::scope                # project commands need the project scope: gh auth refresh -s project
topic::gh::project::owner-number         # a project is identified by --owner (@me, a user, or an org) and its number, taken from gh project list
topic::gh::project::manage               # gh project create --title / edit (--title, -d, --readme, --visibility) / close (--undo) / delete / view -w / list --closed
topic::gh::project::copy-template        # gh project copy --source-owner --target-owner --title (--drafts); gh project mark-template (--undo) for an org's projects
topic::gh::project::fields               # gh project field-list / field-create --name --data-type TEXT|SINGLE_SELECT|DATE|NUMBER (--single-select-options) / field-delete --id
topic::gh::project::item-add             # gh project item-add N --owner o --url <issue-or-PR-URL>; gh project item-create --title --body adds a draft issue
topic::gh::project::item-list            # gh project item-list N --owner o --query "assignee:@me -status:Done" --field Status; -L default 30
topic::gh::project::item-edit            # gh project item-edit --id --project-id --field-id with --text|--number|--date|--single-select-option-id|--iteration-id or --clear; --field Name --value
topic::gh::project::item-archive         # gh project item-archive --id (--undo) / gh project item-delete --id: archive or remove an item
topic::gh::project::link                 # gh project link / unlink N -R repo or -T team: show a project on a repository or a team
topic::gh::project::json                 # project commands take --format json, not --json fields, then -q/--jq or -t/--template
```

---

## Discussions

```
topic::gh::discussion::list              # gh discussion list (preview): -c category, --answered, -A author, -l label, -S search, -s open|closed|all
topic::gh::discussion::view              # gh discussion view n -c (comments, --order oldest|newest) -w; a comment ID or URL opens that comment
topic::gh::discussion::create-edit       # gh discussion create -c <category> -t -b (every discussion has a category); gh discussion edit -t -b -c --add-label/--remove-label
topic::gh::discussion::comment           # gh discussion comment n -b: add a comment; given a comment ID or URL it replies to it; --edit, --delete (--yes)
```

---

## Releases

```
topic::gh::release::create               # gh release create v1.2.0 [files…] -t title -n notes / -F notes.md; a missing tag is created on GitHub from --target (default branch)
topic::gh::release::generate-notes       # --generate-notes (GitHub's notes from merged PRs; -n prepends text), --notes-start-tag <prev>, --notes-from-tag (the tag's annotation)
topic::gh::release::draft-prerelease     # -d/--draft, -p/--prerelease, --latest / --latest=false; gh release edit <tag> --draft=false publishes a draft
topic::gh::release::tag-checks           # --verify-tag aborts unless the tag already exists on the remote; --fail-on-no-commits; a tag created on GitHub needs git fetch --tags
topic::gh::release::assets               # gh release upload <tag> dist/* (--clobber replaces); file#label sets a display label; gh release delete-asset <tag> <name>
topic::gh::release::download             # gh release download [tag] -p "*.tar.gz" -D dir / -O file (- for stdout) / -A zip|tar.gz source archive; --skip-existing, --clobber
topic::gh::release::list-view            # gh release list (--exclude-drafts, --exclude-pre-releases, -O asc) / gh release view [tag] (the latest by default) -w --json
topic::gh::release::edit-delete          # gh release edit <tag> -t -n --tag (rename the tag) / gh release delete <tag> -y --cleanup-tag (also delete the git tag)
topic::gh::release::verify               # gh release verify [tag] / gh release verify-asset [tag] <file>: check a release's signed attestation, and that a file came from it
topic::gh::release::discussion           # --discussion-category "Announcements": open a discussion for the release on create, or when a draft is published
```

---

## GitHub Actions

The `workflow`, `run`, and `cache` command groups. Workflow syntax itself is out of scope.

```
topic::gh::actions::workflow-list        # gh workflow list (-a includes disabled ones) / gh workflow view <name|id|file> (-y prints the YAML, -r ref, -w)
topic::gh::actions::workflow-run         # gh workflow run deploy.yml -r branch -f env=prod: a workflow_dispatch event; the workflow must declare on.workflow_dispatch
topic::gh::actions::workflow-inputs      # inputs by prompt, -f/--raw-field strings, -F/--field with @file, or JSON on stdin with --json: echo '{"env":"prod"}' | gh workflow run x --json
topic::gh::actions::workflow-toggle      # gh workflow disable / enable <workflow>: stop or resume all its triggers without editing the file
topic::gh::actions::run-list             # gh run list -w workflow -b branch -e event -s status -u user -c sha --created ">2026-01-01"; -L default 20
topic::gh::actions::run-view             # gh run view [id] -v (job steps), -j job, -a attempt, -w; --exit-status exits non-zero when the run failed
topic::gh::actions::run-logs             # gh run view --log, or --log-failed for only the failed steps; -j narrows to one job
topic::gh::actions::run-watch            # gh run watch <id> --exit-status --compact -i: follow a run live; not with fine-grained PATs (no checks:read)
topic::gh::actions::run-rerun            # gh run rerun <id>, --failed (failed jobs and their dependents), -j <job id>, -d (debug logging)
topic::gh::actions::job-id               # the job number in a browser URL is not the job ID: gh run view <id> --json jobs --jq '.jobs[] | {name, databaseId}'
topic::gh::actions::run-cancel-delete    # gh run cancel <id> (--force) / gh run delete <id>
topic::gh::actions::artifacts            # gh run download [id] -n name / -p glob / -D dir: download a run's artifacts; without an id it prompts for a run
topic::gh::actions::cache                # gh cache list (-k key prefix, -r ref, -S size_in_bytes) / gh cache delete <id|key> or --all (-r ref, --succeed-on-no-caches)
```

---

## Secrets and Variables

```
topic::gh::secrets::set                  # gh secret set NAME: the value from a prompt, -b, or stdin (gh secret set KEY < key.pem); encrypted locally before it is sent
topic::gh::secrets::levels               # levels: the repo (default), -e environment, -o org, -u user (Codespaces); org secrets: -v all|private|selected, -r repos
topic::gh::secrets::apps                 # -a actions|agents|codespaces|dependabot: whose secret it is — Dependabot runs read Dependabot secrets, not Actions secrets
topic::gh::secrets::env-file             # -f .env: set many secrets, or variables, at once from a dotenv file
topic::gh::secrets::list-delete          # gh secret list / gh secret delete NAME with the same -e/-o/-u/-a: names and update dates only, never values
topic::gh::secrets::no-store             # --no-store prints the encrypted base64 value instead of storing it, for a call to the REST API
topic::gh::secrets::variables            # gh variable set NAME -b value / get / list / delete (-e, -o, -r, -v, -f): Actions configuration variables (vars.NAME), stored in clear
topic::gh::secrets::default-repo         # gh repo set-default does not apply to repository and environment secrets: pass -R to be sure which repo gets the secret
```

---

## API

```
topic::gh::api::rest                     # gh api repos/{owner}/{repo}/issues: a REST path relative to the API root, sent with gh's token and host
topic::gh::api::graphql                  # gh api graphql -f query='query($n:Int!){…}' -F n=5: every field except query and operationName becomes a variable
topic::gh::api::placeholders             # {owner}, {repo}, {branch} filled from the current repo or GH_REPO, in the endpoint and -F values; quote the braces in PowerShell
topic::gh::api::fields                   # -f/--raw-field always sends a string; -F/--field converts true, false, null, and integers, and reads @file or @- (stdin)
topic::gh::api::method                   # GET by default, POST as soon as a field is added; -X PATCH|PUT|DELETE; -X GET sends the fields as a query string
topic::gh::api::nested                   # nested key[sub]=v, arrays key[]=a key[]=b, an empty array key[]; --input file.json (or -) sends a raw body, fields go to the query string
topic::gh::api::paginate                 # --paginate requests every page; --slurp wraps the pages in one array; GraphQL needs $endCursor and pageInfo{hasNextPage,endCursor}
topic::gh::api::headers                  # -H "Accept: application/vnd.github.raw+json", -H "X-GitHub-Api-Version: …"; -i prints the status line and headers; -p previews
topic::gh::api::output                   # -q/--jq and -t/--template on the response, no --json needed; --silent drops the body; --verbose prints the full request and response
topic::gh::api::cache                    # --cache 1h reuses a cached response for that long; gh config clear-cache empties the cache
topic::gh::api::hostname                 # --hostname ghes.example.com: call another host than github.com, or than the current repo's
topic::gh::api::rate-limit               # gh api rate_limit: the quota left per resource (core, search, graphql); a 403 or 429 when one is exhausted
```

---

## Search

```
topic::gh::search::repos                 # gh search repos <query> --language go --stars ">1000" --topic cli --owner o --sort stars --include-forks only|true|false
topic::gh::search::issues                # gh search issues <query> -R repo, --owner, --state, --label, --assignee, --author, --no-assignee, --include-prs
topic::gh::search::prs                   # gh search prs --review-requested @me --state open, --review approved|changes_requested, --checks failure, --merged, --draft
topic::gh::search::code                  # gh search code "fmt.Println" --language go --filename main.go --extension, -R, --owner; --match file|path
topic::gh::search::code-legacy           # gh search code uses GitHub's legacy code search engine: no regex, results can differ from github.com
topic::gh::search::commits               # gh search commits --author, --committer-date, --hash, --merge, -R; --sort author-date|committer-date
topic::gh::search::qualifiers            # a query plus flags: the flags become qualifiers (--label bug = label:bug); ranges like ">=100" and "2026-01-01..2026-06-30"
topic::gh::search::exclusion             # exclude with -label:bug after --: gh search issues -- "query -label:bug" (PowerShell: --% … --), so the hyphen isn't read as a flag
topic::gh::search::advanced              # advanced issue search: AND, OR, and parentheses passed as separate arguments, not inside one quoted string; not with --web
topic::gh::search::semantic              # gh search issues --search-type semantic|hybrid: ranked by relevance, one page only, no --sort or --order, not on GHES
topic::gh::search::vs-list               # gh search spans all of GitHub (narrow with -R or --owner); gh pr list -S and gh issue list -S search only the current repo
```

---

## Browsing and Status

```
topic::gh::nav::browse                   # gh browse: the repo's home page; gh browse 123 (issue or PR), gh browse src/main.go:42, gh browse <commit-sha>
topic::gh::nav::browse-flags             # -b branch, -c [sha] commit, --blame, -s settings, -a actions, -r releases, -p projects, -w wiki
topic::gh::nav::no-browser               # gh browse -n prints the URL instead of opening it: for scripts, SSH sessions, and links to share
topic::gh::nav::status                   # gh status: assigned issues and PRs, review requests, mentions, and repository activity across repos; -o org, -e exclude repos
topic::gh::nav::org-list                 # gh org list: the organizations of the authenticated user
```

---

## Gists

```
topic::gh::gist::create                  # gh gist create a.py b.md -d desc: secret by default, -p public; - reads stdin (-f names the file); -w opens it
topic::gh::gist::list-view               # gh gist list (--public, --secret, --filter regex, --include-content; -L default 10) / gh gist view id -r raw, -f file, --files
topic::gh::gist::edit                    # gh gist edit id -f file / -a add / -r remove / -d description; gh gist rename id old new
topic::gh::gist::clone-delete            # gh gist clone id [dir]: a gist is a git repository; gh gist delete id --yes
```

---

## SSH and GPG Keys

```
topic::gh::keys::ssh-key                 # gh ssh-key add ~/.ssh/id_ed25519.pub -t title / list / delete <id> -y: SSH keys on your account; needs admin:public_key
topic::gh::keys::ssh-signing             # gh ssh-key add --type signing: register an SSH key for commit signing (git's gpg.format ssh), apart from an authentication key
topic::gh::keys::gpg-key                 # gh gpg-key add key.asc -t title / list / delete <id> -y: GPG public keys that mark signed commits Verified
```

---

## Codespaces

```
topic::gh::codespace::scope              # Codespaces commands need the codespace scope: gh auth refresh -h github.com -s codespace; alias gh cs
topic::gh::codespace::create             # gh cs create -R repo -b branch -m machine --devcontainer-path --idle-timeout 30m --retention-period 72h -d name
topic::gh::codespace::list-view          # gh cs list (-R, -o org, --json) / gh cs view -c name: state, machine, branch, and git status
topic::gh::codespace::ssh                # gh cs ssh -c name [-- ssh flags] [command]; gh cs ssh --config >> ~/.ssh/config for plain ssh, scp, and IDEs
topic::gh::codespace::code               # gh cs code: open in local VS Code (--insiders) or -w in the browser; gh cs jupyter for JupyterLab
topic::gh::codespace::cp                 # gh cs cp -r ./src remote:dir: remote: marks the codespace side, relative to its home; -e expands remote globs (unsafe with untrusted input)
topic::gh::codespace::ports              # gh cs ports / gh cs ports forward 8080:8080 / gh cs ports visibility 8080:public|private|org
topic::gh::codespace::lifecycle          # gh cs stop / rebuild (--full) / edit -m -d / delete (-c, --all, --days N, -f with unsaved changes); gh cs logs -f
```

---

## Rulesets

Read-only: gh shows rulesets and never edits them.

```
topic::gh::ruleset::list                 # gh ruleset list (alias gh rs): the repo's rulesets plus the org-level ones (-p, default true); -o org for an org's rulesets
topic::gh::ruleset::view                 # gh ruleset view <id> (-o for an org ruleset): its target, enforcement, bypass list, and rules
topic::gh::ruleset::check                # gh ruleset check <branch> / --default: every rule that applies to a branch, from all rulesets — why a push or merge is refused
```

---

## Extensions

```
topic::gh::ext::model                    # an extension is a repository named gh-<name> holding an executable gh-<name>; gh <name> runs it with all arguments
topic::gh::ext::install                  # gh extension install owner/gh-foo (--pin tag|sha, --force); gh extension install . installs the local directory during development
topic::gh::ext::manage                   # gh ext list / upgrade <name> or --all (--dry-run, --force) / remove <name>; an upgrade notice every 24h (GH_NO_EXTENSION_UPDATE_NOTIFIER)
topic::gh::ext::discover                 # gh ext search <query> (--owner, --license, --sort stars) and gh ext browse (a TUI); the gh-extension topic on GitHub
topic::gh::ext::create                   # gh ext create name: a script (bash) extension; --precompiled=go or --precompiled=other for compiled binaries
topic::gh::ext::precompiled              # a precompiled extension ships one release asset per OS and architecture, built by the cli/gh-extension-precompile action
topic::gh::ext::exec                     # an extension can't override a core command; gh extension exec <name> runs one whose name clashes with one
topic::gh::ext::trust                    # extensions are not verified, signed, or endorsed by GitHub: installing one trusts its publisher — read the source, pin a version
topic::gh::ext::env                      # gh sets GH_EXTENSION=1 and GH_PATH for an extension, which calls back into gh (gh api) and so inherits gh's login
```

---

## Aliases

```
topic::gh::alias::set                    # gh alias set pv 'pr view': gh pv -w 123 runs gh pr view -w 123; extra arguments are appended
topic::gh::alias::placeholders           # $1, $2 in the expansion take positional arguments: gh alias set epicsBy 'issue list --author="$1" --label=epic'
topic::gh::alias::shell                  # -s/--shell, or an expansion starting with !: run through sh, for pipes and several commands
topic::gh::alias::multi-word             # an alias name with a space acts like a subcommand: gh alias set 'issue mine' 'issue list --mention @me'
topic::gh::alias::stdin                  # gh alias set name -: read the expansion from stdin, to avoid nested quoting
topic::gh::alias::manage                 # gh alias list / delete <name> or --all / import aliases.yml (or -) with --clobber; aliases are kept in config.yml
topic::gh::alias::builtin                # gh co is the built-in alias for gh pr checkout; an alias can't shadow a core command
```

---

## Attestations

```
topic::gh::attestation::verify           # gh attestation verify <file> or oci://<image> --owner org / --repo owner/repo: check the artifact's signed provenance
topic::gh::attestation::identity         # narrow the signer: --signer-workflow owner/repo/.github/workflows/release.yml, --signer-repo, --cert-identity(-regex), --cert-oidc-issuer
topic::gh::attestation::predicate        # --predicate-type defaults to https://slsa.dev/provenance/v1; pass another type for an SBOM or a custom attestation
topic::gh::attestation::source           # --source-ref refs/heads/main and --source-digest pin the source commit; --deny-self-hosted-runners rejects self-hosted builds
topic::gh::attestation::offline          # gh attestation download (a .jsonl bundle) and gh attestation trusted-root > trusted_root.jsonl, then verify -b --custom-trusted-root
topic::gh::attestation::oci              # oci://ghcr.io/o/img:tag reads the image digest from the registry (log in first); --bundle-from-oci takes attestations stored there
topic::gh::attestation::producing        # attestations come from actions/attest-build-provenance (or actions/attest) with id-token: write and attestations: write; gh only checks them
topic::gh::attestation::trust-roots      # Sigstore's public-good instance for public repositories, GitHub's own for private ones; --no-public-good, --hostname
```

---

## Agents and Copilot

```
topic::gh::agent::task-create            # gh agent-task create "…" (preview): start a Copilot coding agent task that ends in a PR; -b base, -a custom agent, -F file, --follow
topic::gh::agent::task-list-view         # gh agent-task list / gh agent-task view <session|PR> --log --follow -w: the agent's sessions and logs
topic::gh::agent::copilot                # gh copilot [-- args] (preview): run the GitHub Copilot CLI, downloaded if it isn't on PATH; --remove deletes the download
topic::gh::agent::copilot-assign         # @copilot in gh issue edit --add-assignee or gh pr edit --add-reviewer: give Copilot an issue, or ask it for a review
topic::gh::agent::old-copilot-ext        # the retired gh-copilot extension (gh copilot suggest / explain) vs today's gh copilot, which launches the agentic Copilot CLI
```

---

## Agent Skills

```
topic::gh::skill::install                # gh skill install owner/repo [skill[@version]] (preview): --agent claude-code|github-copilot|cursor|…, --scope project|user, --all, --pin
topic::gh::skill::discover               # gh skill search <query> (--owner) and gh skill preview owner/repo [skill]: find a skill and read it before installing
topic::gh::skill::manage                 # gh skill list (--agent, --scope) / gh skill update [skill…] (--all, --dry-run, --unpin, --force): installed skills and their versions
topic::gh::skill::publish                # gh skill publish [dir] --tag v1.0.0: release skills from a repository; --dry-run validates, --fix strips install metadata
topic::gh::skill::locations              # --allow-hidden-dirs finds skills under .claude/skills/ or .agents/skills/; --dir installs to a custom path; --from-local
```

---

## Event Streams

Added in gh 2.105, in preview.

```
topic::gh::event::listen                 # gh event listen --resource <PR URL> --event <type>: wait for a PR change instead of polling; one CloudEvent JSON object per line
topic::gh::event::types                  # com.github.pull_request.<x>.v1 for x: review.submitted, state.changed, head.changed, merge_conflict, check_suite.status.changed
topic::gh::event::exit                   # exits after the first event; --count N, or --follow to keep listening; --timeout 30m exits with status 8; -q/--jq per event
topic::gh::event::semantics              # no replay of earlier changes or of a disconnect; an event may repeat; the payload holds only data.api_url — read the PR's state after each
topic::gh::event::subscriptions          # gh event subscription create|list|view|delete: create is idempotent; a subscription expires after 24 hours; listen --subscription <id>
topic::gh::event::availability           # pull requests on github.com only, for accounts enabled for the preview; not on GHES or GHE.com
```

---

## Output Formatting

```
topic::gh::output::json                  # --json number,title,author: JSON with the named fields; --json with no field list prints the fields available
topic::gh::output::jq                    # -q/--jq '.[].title' filters --json output with a built-in jq (no jq install); needs --json, except on gh api
topic::gh::output::template              # -t/--template Go templates: {{range .}}{{.title}}{{end}}, plus tablerow, tablerender, timeago, timefmt, color, join, pluck, truncate, hyperlink
topic::gh::output::tty-vs-pipe           # on a TTY: tables, color, relative times, a pager; piped: tab-separated columns, no color — scripts should parse --json, not the table
topic::gh::output::force-tty             # GH_FORCE_TTY=1 (or a column count, or a percentage) keeps terminal formatting when the output is redirected
topic::gh::output::limit                 # list commands fetch -L/--limit items: 30 by default, 20 for gh run list, 10 for gh gist list — raise it before concluding an item is missing
topic::gh::output::escape-sequences      # terminal escape sequences in remote text are neutralized; --allow-escape-sequences (gh api, pr diff, gist view, release download) lets them through
```

---

## Scripting and CI

```
topic::gh::script::exit-codes            # exit codes: 0 success, 1 failure, 2 cancelled, 4 authentication needed; 8 for gh pr checks pending and gh event listen timeout
topic::gh::script::non-interactive       # in scripts: GH_PROMPT_DISABLED=1 (or prompt disabled), every required value as a flag, --yes for confirmations
topic::gh::script::actions-token         # in GitHub Actions: env GH_TOKEN: ${{ github.token }}; the job's permissions: block limits what gh can do with it
topic::gh::script::actions-runners       # gh is preinstalled on GitHub-hosted runners; in a job without a checkout, set GH_REPO or pass -R so gh knows the repo
topic::gh::script::token-limits          # events made with GITHUB_TOKEN start no new workflow runs (except workflow_dispatch, repository_dispatch); another repo needs a GitHub App token or a PAT
topic::gh::script::body-file             # long bodies from a file or stdin: -F body.md, or -F - with a heredoc, instead of quoting Markdown in -b
topic::gh::script::loops                 # act on each item of a list: gh pr list -l stale --json number --jq '.[].number' | xargs -n1 gh pr close
topic::gh::script::wait-for-ci           # waiting on CI: gh pr checks --watch --fail-fast, gh run watch --exit-status, or gh event listen instead of a polling loop
```

---

## Troubleshooting

```
topic::gh::debug::gh-debug               # GH_DEBUG=1 prints verbose output on stderr; GH_DEBUG=api adds the HTTP traffic; gh api --verbose for one request
topic::gh::debug::missing-scope          # "missing required scopes [project]": gh auth refresh -s project; gh auth status lists the token's scopes
topic::gh::debug::env-token-wins         # GH_TOKEN or GITHUB_TOKEN set in the shell overrides the stored login, and gh auth login or refresh refuses until it is unset
topic::gh::debug::sso                    # an organization with SAML SSO: the token must be authorized for that org, or the API answers 403 for its resources
topic::gh::debug::wrong-repo             # a command acts on the wrong repo in a clone with origin and upstream: gh repo set-default, or -R OWNER/REPO
topic::gh::debug::ghes                   # GHES: one login per host (gh auth login -h host), GH_HOST or --hostname outside a clone, GH_ENTERPRISE_TOKEN for its token
```

---

## Bloom's Guidance

### Bloom's — the most common gap for GitHub CLI

GitHub CLI decks fill up with `bloom::remember` cards (which flag squashes a merge, which flag deletes the branch)
because every command has a dozen flags that are easy to quiz. The gap is at `bloom::understand`: how gh picks the
host, the account, and the repository for a command — `-R`, `GH_REPO`, the remotes, `gh repo set-default`, and a
`GH_TOKEN` that silently overrides the stored login — and why `gh pr merge` sometimes enables auto-merge or joins a
merge queue instead of merging. `bloom::apply` is where gh earns its place: scripts that list with `--json`, filter
with `--jq`, and act on each item, a `workflow_dispatch` run with typed inputs, or a CI job with the right token and
permissions. `bloom::analyze` is diagnosis: a PR opened against the fork instead of its parent, a 403 from an SSO
organization, a missing scope, exit code 8 from `gh pr checks`, or `gh run watch` failing under a fine-grained token.
`bloom::evaluate` weighs the ways to do one job: `gh api` against a built-in command, `--auto` against `--admin`,
`GITHUB_TOKEN` against a GitHub App token, and polling against `gh event listen`.

| Level               | Example card type                                                                                                 |
|---------------------|-------------------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Which `gh pr merge` flag merges only if the pull request's head is still a given commit?                          |
| `bloom::understand` | Why does `gh auth refresh -s project` refuse to run while `GH_TOKEN` is set in the shell?                         |
| `bloom::apply`      | Close every open pull request labeled `stale` with one pipeline of `gh` commands                                  |
| `bloom::analyze`    | In a clone of your fork, `gh pr create` opens the PR against your fork, not its parent. What chose the base repo? |
| `bloom::evaluate`   | A release script must wait for a PR's CI: compare `gh pr checks --watch`, polling `gh api`, and `gh event listen` |

The `bloom::analyze` gap is sharpest across `auth::*`, `concepts::repo-resolution`, and `debug::*`: tokens, scopes,
and the repository gh resolved fail quietly, with an error that names the symptom and not the cause. The
`bloom::evaluate` gap peaks in `pr::merge-*`, `script::*`, and `api::*`, where gh offers several ways to do one job
and the choice changes what a script can do and who it acts as.
