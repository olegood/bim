# Git Tag Taxonomy

Tag taxonomy for Git, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::git` — all Git knowledge lives under this single root.
Search with `tag:topic::git*` to find every card in the ecosystem.

**Scope:** Git as a version control tool: the data model, everyday local and remote commands, branching and merging,
inspecting and rewriting history, internals, configuration, and team workflows. Hosting-platform features (GitHub and
GitLab UIs, CI pipelines) are out of scope; commit message conventions live in `convcommits.md`.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Most Git subtrees stay at two levels (`topic::git::branching`); internals
and workflows are large enough to justify a third.

**Related files:**

- `convcommits.md` — `topic::convcommits::*` owns commit message format and SemVer mapping

---

## Table of Contents

- [Core Concepts](#core-concepts)
- [Local Workflow](#local-workflow)
- [Branching and Merging](#branching-and-merging)
- [Remote Collaboration](#remote-collaboration)
- [History and Inspection](#history-and-inspection)
- [Rewriting History](#rewriting-history)
- [Internals](#internals)
- [Configuration and Tooling](#configuration-and-tooling)
- [Workflows](#workflows)
- [Bloom's Guidance](#blooms-guidance)

---

## Core Concepts

The mental model layer. Cards here answer "what is" and "why does Git work this way."

```
topic::git::concepts::distributed     # every clone is a full repo; no central server; upstream is relative
topic::git::concepts::data-model      # DAG of commits, trees, blobs, tags
topic::git::concepts::sha             # content-addressed storage, SHA-1/SHA-256
topic::git::concepts::refs            # branches, tags, HEAD as pointers to commits
topic::git::concepts::index           # staging area: what it is and why it exists
topic::git::concepts::three-trees     # working tree vs index vs HEAD
topic::git::concepts::detached-head   # what it means, when it happens, how to recover
topic::git::concepts::porcelain-plumbing # high-level vs low-level commands
```

---

## Local Workflow

Day-to-day commands every developer uses constantly.

```
topic::git::local::init               # git init, bare vs non-bare repos
topic::git::local::staging            # add, add -p, add -i, rm, mv
topic::git::local::committing         # commit, commit --amend, commit -v
topic::git::local::status             # status, diff, diff --staged
topic::git::local::stash              # stash push/pop/apply/drop/list, stash -u
topic::git::local::ignoring           # .gitignore patterns, .gitignore_global, git check-ignore
topic::git::local::cleaning           # git clean -fd, -x, dry run
```

---

## Branching and Merging

```
topic::git::branching::basics         # branch, checkout, switch, branch -d/-D
topic::git::branching::merge          # merge, fast-forward vs 3-way, --no-ff
topic::git::branching::conflicts      # conflict markers, resolving, abort
topic::git::branching::rebase         # rebase, rebase onto, --autosquash
topic::git::branching::rebase-vs-merge # when to use each; golden rule of rebasing
topic::git::branching::cherry-pick    # cherry-pick, -x flag, ranges
topic::git::branching::worktrees      # git worktree add/list/remove
```

---

## Remote Collaboration

```
topic::git::remote::basics            # remote add/remove/rename, origin convention
topic::git::remote::fetch             # fetch, fetch --prune, tracking branches
topic::git::remote::pull              # pull, pull --rebase, pull --ff-only
topic::git::remote::push              # push, push -u, push --force-with-lease
topic::git::remote::tracking          # upstream tracking, @{u}, set-upstream
topic::git::remote::authentication    # SSH keys, HTTPS tokens, credential helpers
topic::git::remote::submodules        # submodule add/update/foreach, detached HEAD in submodules
```

---

## History and Inspection

```
topic::git::history::log              # log, --oneline, --graph, --decorate, -p
topic::git::history::log-filtering    # --author, --since, --grep, -S (pickaxe), -G
topic::git::history::diff             # diff between commits, branches, files
topic::git::history::show             # show a commit, tree, blob, tag
topic::git::history::blame            # blame, -L, -C (copy detection)
topic::git::history::bisect           # bisect start/good/bad/run — binary search for bugs
topic::git::history::reflog           # reflog, recovering lost commits, expire
```

---

## Rewriting History

High-risk, high-value. Deserves its own subtree because mistakes are expensive.

```
topic::git::rewrite::amend            # commit --amend, amending author/message/files
topic::git::rewrite::reset            # reset --soft/--mixed/--hard; what each changes
topic::git::rewrite::revert           # revert vs reset; reverting a merge commit
topic::git::rewrite::interactive-rebase # rebase -i: reword, edit, squash, fixup, drop
topic::git::rewrite::filter-branch    # filter-branch and git-filter-repo (prefer filter-repo)
topic::git::rewrite::force-push       # when it's safe, --force-with-lease vs --force
```

---

## Internals

For understanding what Git is actually doing. Cards here unlock deep debugging ability.

```
topic::git::internals::objects        # blob, tree, commit, tag object formats
topic::git::internals::pack-files     # pack files, delta compression, gc
topic::git::internals::refs-on-disk   # .git/refs/, packed-refs, symrefs
topic::git::internals::index-format   # index file structure, cache entries
topic::git::internals::hooks          # pre-commit, commit-msg, post-merge, pre-push
topic::git::internals::plumbing       # cat-file, hash-object, ls-tree, rev-parse
```

---

## Configuration and Tooling

```
topic::git::config::scopes            # system / global / local / worktree precedence
topic::git::config::aliases           # git config alias.*, useful alias patterns
topic::git::config::core-settings     # core.editor, core.autocrlf, core.ignorecase
topic::git::config::diff-merge-tools  # difftool, mergetool, external tool config
topic::git::config::signing           # GPG/SSH commit signing, -S flag, verification
```

---

## Workflows

Strategy-level knowledge — how teams use Git, not just individual commands.

```
topic::git::workflows::gitflow        # main/develop/feature/release/hotfix branches
topic::git::workflows::trunk-based    # short-lived branches, feature flags, CI discipline
topic::git::workflows::forking        # fork, upstream remote, PR/MR lifecycle
topic::git::workflows::pr-etiquette   # commit hygiene, PR size, review conventions
topic::git::workflows::monorepo       # sparse checkout, partial clone, worktrees at scale
topic::git::workflows::tagging        # lightweight vs annotated tags, versioning conventions
```

---

## Bloom's Guidance

### Bloom's — the most common gap for Git

Git decks tend to be all `bloom::remember` (what does `--force-with-lease` do?) with
almost no `bloom::apply` or `bloom::analyze`. The dangerous gap is knowing commands
without knowing *when* to use them and *what state they leave the repo in*.

| Level               | Example card type                                                                        |
|---------------------|------------------------------------------------------------------------------------------|
| `bloom::remember`   | What does `git reset --soft HEAD~1` do to the index?                                     |
| `bloom::understand` | Why does rebasing rewrite SHA hashes even if the diff is identical?                      |
| `bloom::apply`      | You committed a secret to `main`. What sequence of commands removes it from all history? |
| `bloom::analyze`    | Given this reflog, reconstruct what sequence of operations produced it                   |
| `bloom::evaluate`   | Should this team use rebase or merge? Justify given their CI setup                       |

The `bloom::analyze` level is especially valuable for `rewrite::*` and `internals::*`
cards — understanding what state the repo is in after a complex operation is the real skill.
