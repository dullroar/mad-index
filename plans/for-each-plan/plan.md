---
gist: "Read me when: you want to see the format of a plan. (Template only. Copy this folder to start a plan.)"
---

# Plan: <plan name>

This file is the high-level plan. The detail is in `steps/`.

## Approach

Describe the approach in a few short paragraphs. Name the main decisions and why.

## Steps

| Step | Goal | Depends on |
| --- | --- | --- |
| 01-first-step | <one sentence> | none |

## Parallelism

Name the steps that can run at the same time. They must not touch the same files.

Run `python3 scripts/plan_preflight.py plans/<plan-name>` before the first run.
It must pass.

## Test schedule

The gate of a step runs the tests that prove its change. A broader level runs at another time.

| Level | Command | When |
| --- | --- | --- |
| Focused | `<tests of the files that the step changes>` | The gate of each step. |
| Owed | `<level that test-levels.toml names for a sensitive path>` | Before the merge of a step that changes such a path. |
| Full | `<the full level of test-levels.toml>` | Acceptance, on the plan head when all steps are done. |

Name each step that changes a shared fixture, test discovery, a security control or test infrastructure. The `escalate` rules of `test-levels.toml` cover these paths.

See the [planner guide of the runner](https://github.com/dullroar/ralph-looper/blob/main/docs/planning.md#the-test-schedule).

## Risks

- A later step adds a registry entry that earlier tests call or count. Include
  those test files in the later step's `touches`. State which setup may change.
- <Risk and how you handle it.>
