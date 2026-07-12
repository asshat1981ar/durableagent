---
name: google-play
description: Deploy an Android app to Google Play Console via Gradle Play Publisher or manual upload.
version: 0.1.0
author: DurableAgent
license: MIT
metadata:
  hermes:
    tags: [android, deploy, google-play, release]
---

# google-play

## Overview

Publish Android app bundles (AAB/APK) to Google Play. Use Gradle Play Publisher (`com.github.triplet.play`) for CI/CD, or the Play Console for manual releases.

## When to Use

- Build a release AAB/APK.
- Publish to internal/alpha/beta/production tracks.
- Update Play Store metadata.

## Commands

```bash
./gradlew bundleProdRelease
# With Gradle Play Publisher configured:
./gradlew publishProdRelease
```

## Verification Checklist

- [ ] `upload-keystore.jks` and `play-account.json` are excluded from git.
- [ ] App signing is configured in `build.gradle.kts`.
- [ ] Play Console API access service account exists.
- [ ] Release track specified (internal/alpha/beta/production).
- [ ] Version code incremented.

## Common Pitfalls

1. Missing `PLAY_ACCOUNT_JSON` env var or encrypted secret.
2. Uploading a debug build instead of release.
3. Version code collision with existing Play artifact.
