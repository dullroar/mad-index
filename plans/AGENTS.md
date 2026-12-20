# Plans index

<!-- IMMUTABLE HEADER: do not edit the text above the BEGIN marker. -->

This folder holds the plans for agents. Humans read `docs/` instead.

- One plan is one folder: `plans/<plan-name>/`. Copy `for-each-plan/` to start a plan.
- `goal.md` holds the goal and the Ralph loop prompt near the top. `plan.md` holds the high-level plan and has a `gist` front-matter key. `steps/` holds one Markdown file for each step.
- A step is small. A small model or agent can implement, test and verify it alone.
- Run a plan in its own Git worktree, on its own branch. Do not work on `main`, because only a PR whose checks pass can change it.
- Steps that run at the same time must not touch the same files (see `touches` in the step front matter), because their changes can conflict.
- A plan must survive a stop at any time. Another agent must be able to continue from the files in the repository. Record status, progress and evidence in the step files. Do not keep progress only in chat, because the next agent needs it in the repository.
- Runtime output (logs, usage records, locks) goes outside the repository, in `~/repo-work/<repo>/<plan>/` (`%USERPROFILE%\repo-work\<repo>\<plan>\` on Windows). Do not track it, because logs can hold private data.
- Do not put PII, secrets or personal paths in a plan, because Git tracks plans and they can become public.
- Write in Simplified Technical English (ASD-STE100).
- This file is generated. Run `python3 scripts/build_indexes.py` after any change. Do not edit the list below by hand, because the generator replaces it.

Read the list. Open only the plans whose "Read me when" line matches your task.

<!-- BEGIN GENERATED INDEX -->

* [completion/plan.md](./completion/plan.md)
  Read me when: you need to qualify the six MAD domains, validate the method, run private shadow editions or release and maintain the index.
* [for-each-plan/plan.md](./for-each-plan/plan.md)
  Read me when: you want to see the format of a plan. (Template only. Copy this folder to start a plan.)
* [incremental/plan.md](./incremental/plan.md)
  Read me when: you are qualifying an incremental experimental MAD domain and preserving the six-source research program.
* [provisional-domains/plan.md](./provisional-domains/plan.md)
  Read me when: qualifying faster Hazard and Geopolitical measures and their companion private shadow captures.
* [six-domain-expansion/plan.md](./six-domain-expansion/plan.md)
  Read me when: you are qualifying the remaining MAD domains or implementing the local expanded experimental basket.
* [validation-shadow/plan.md](./validation-shadow/plan.md)
  Read me when: validating the accepted six-domain candidate and operating its private prospective shadow captures.

<!-- END GENERATED INDEX -->
