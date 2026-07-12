---
name: flaky-test
description: Investigate, reproduce, and stabilize flaky automated tests.
version: 0.1.0
author: DurableAgent
license: MIT
metadata:
  hermes:
    tags: [testing, flaky, android, debugging]
---

# flaky-test

## Overview

Systematic approach to diagnosing and fixing flaky tests, especially Android UI tests and async unit tests.

## When to Use

- A test passes locally but fails in CI, or fails intermittently.
- UI test races with animations, network, or async data.

## Commands

```bash
# Run a single test repeatedly
./gradlew :feature-x:connectedDebugAndroidTest -Pandroid.testInstrumentationRunnerArguments.class=com.x.FlakyTest
# Stress test with pytest repeat
PYTHONPATH=src:.deps python3 -m pytest tests/test_x.py --count=50
```

## Verification Checklist

- [ ] Test reproduces locally under stress.
- [ ] Root cause identified (timing, state leak, random data, resource).
- [ ] Fix targets root cause, not symptom.
- [ ] Test passes 50+ consecutive runs.
- [ ] CI environment differences considered (emulator API level, RAM, parallel jobs).

## Common Pitfalls

1. Adding `Thread.sleep` instead of proper idling resource or `waitFor`.
2. Ignoring shared state between tests.
3. Using real time in tests instead of test schedulers/dispatchers.
