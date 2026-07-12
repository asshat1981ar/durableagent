---
name: jetpack-compose
description: Build, test, and debug Jetpack Compose UI components and screens.
version: 0.1.0
author: DurableAgent
license: MIT
metadata:
  hermes:
    tags: [android, ui, jetpack-compose]
---

# jetpack-compose

## Overview

Guidance for Jetpack Compose UI work: components, theming, previews, UI tests, and state hoisting.

## When to Use

- Create or edit a Compose screen or component.
- Write/fix Compose UI tests.
- Theme or animate Compose UI.

## Commands

```bash
./gradlew :feature-x:testDebugUnitTest
./gradlew :feature-x:connectedDebugAndroidTest
```

## Verification Checklist

- [ ] `@Preview` exists for new screens/components.
- [ ] Semantics/matchers used in UI tests instead of brittle coordinates.
- [ ] Theme values read from `MaterialTheme` or project theme.
- [ ] State hoisted to ViewModel or parent where appropriate.

## Common Pitfalls

1. Using `remember` for data that should survive recompositions from ViewModel.
2. Hardcoded colors/dimens instead of theme tokens.
3. UI tests relying on text that changes often.
