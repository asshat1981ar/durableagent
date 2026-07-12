---
name: github-actions
description: Create, debug, and optimize GitHub Actions workflows for Android or Python projects.
version: 0.1.0
author: DurableAgent
license: MIT
metadata:
  hermes:
    tags: [ci-cd, github, automation, workflows]
---

# github-actions

## Overview

Define CI/CD pipelines as `.github/workflows/*.yml`. Trigger on push/PR, run tests/lint/build, and upload artifacts.

## When to Use

- Add CI for Android or Python project.
- Debug failing workflow.
- Optimize cache or matrix strategy.

## Template

```yaml
name: CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: 17
      - run: ./gradlew testMockDebugUnitTest
```

## Verification Checklist

- [ ] Workflow YAML is valid (use `actionlint` if available).
- [ ] Secrets are referenced via `${{ secrets.NAME }}`.
- [ ] Caches use stable keys.
- [ ] Artifacts uploaded on failure for debugging.

## Common Pitfalls

1. Running on `macos-latest` unnecessarily for Android (slower/expensive).
2. Forgetting `fetch-depth: 0` when git history matters.
3. Hardcoding API keys in workflow files.
