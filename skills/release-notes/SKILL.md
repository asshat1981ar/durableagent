---
name: release-notes
description: Draft release notes and changelogs from git commits, PRs, and issue metadata.
version: 0.1.0
author: DurableAgent
license: MIT
metadata:
  hermes:
    tags: [release, documentation, git, changelog]
---

# release-notes

## Overview

Generate human-readable release notes from git history. Prefer conventional commits, PR titles, or milestone issues.

## When to Use

- Prepare a GitHub/GitLab release.
- Write changelog for app store listing.
- Summarize changes for stakeholders.

## Commands

```bash
# Raw commit list since last tag
git log $(git describe --tags --abbrev=0)..HEAD --oneline
# PRs merged (requires gh CLI)
gh pr list --search "is:merged merged:>$(git describe --tags --abbrev=0)" --json title,number,author
```

## Verification Checklist

- [ ] Scope covers only changes since previous release tag.
- [ ] Breaking changes are clearly highlighted.
- [ ] Contributors credited.
- [ ] Version number matches tag.

## Common Pitfalls

1. Including non-user-facing refactors in user-facing notes.
2. Missing breaking change warnings.
3. Writing notes that only make sense to the author.
