---
name: kotlin-migration
description: Safely migrate Kotlin version, stdlib, and language features across modules.
version: 0.1.0
author: DurableAgent
license: MIT
metadata:
  hermes:
    tags: [android, kotlin, migration, upgrade]
---

# kotlin-migration

## Overview

Upgrade Kotlin and related tooling (Compose compiler, KSP, Gradle, libraries) across an Android project with minimal regressions.

## When to Use

- Bump Kotlin version (e.g., 1.9 → 2.0).
- Update Compose compiler or KSP after Kotlin upgrade.
- Migrate deprecated language features.

## Commands

```bash
./gradlew :chimera-core:test
./gradlew testMockDebugUnitTest
./gradlew detekt
```

## Verification Checklist

- [ ] `gradle/libs.versions.toml` updated consistently.
- [ ] Compose compiler version matches Kotlin version.
- [ ] KSP version matches Kotlin version.
- [ ] All modules compile (`./gradlew compileKotlin`).
- [ ] Tests pass.
- [ ] Detekt passes.
- [ ] Deprecated APIs replaced.

## Common Pitfalls

1. Updating Kotlin without updating KSP/Compose compiler.
2. Mixing `kotlin-stdlib` artifacts with version catalogs.
3. Forgetting to invalidate Gradle caches.
