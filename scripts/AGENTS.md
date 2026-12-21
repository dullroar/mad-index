# Scripts index

<!-- IMMUTABLE HEADER: do not edit the text above the BEGIN marker. -->

This folder holds deterministic scripts for agents and CI: run, test, debug and build. CI scripts start here.

- Each script starts with a comment block that has a line `Run me when: <situation>` in its first 25 lines.
- Scripts must give the same result for the same input. Print clear errors and use exit code 0 only for success.
- Do not put secrets or personal paths in a script, because Git tracks scripts. Read them from the environment.
- This file is generated. Run `python3 scripts/build_indexes.py` after any change. Do not edit the list below by hand, because the generator replaces it.

Read the list. Run only the scripts whose "Run me when" line matches your task.

<!-- BEGIN GENERATED INDEX -->

* [bts_shipping.py](./bts_shipping.py)
  Run me when: I reproduce shipping percentiles from the reviewed local BTS CSV.
* [build_indexes.py](./build_indexes.py)
  Run me when: I added, renamed, deleted or changed the gist of a memory, a plan or a script, and before every pull request.
* [check_context.py](./check_context.py)
  Run me when: I changed any context file, and before every pull request.
* [controls-requirements.txt](./controls-requirements.txt)
  Run me when: I change the pinned version of the controls library.
* [ctx_common.py](./ctx_common.py)
  Run me when: never directly. Other scripts in this folder import it.
* [dashboard.py](./dashboard.py)
  Run me when: gatherers, public inputs, or the weekly dashboard change.
* [dashboard_daily.py](./dashboard_daily.py)
  Run me when: validating provisional observations and their revision history.
* [dashboard_monitor.py](./dashboard_monitor.py)
  Run me when: updating or replaying the Health and Shipping dashboard analyses.
* [dashboard_publish.py](./dashboard_publish.py)
  Run me when: the signed-in publisher checks for reviewed dashboard changes.
* [dashboard_reference.py](./dashboard_reference.py)
  Run me when: reducing approved weekly reference inputs offline.
* [dashboard_refresh.py](./dashboard_refresh.py)
  Run me when: rehearsing a hosted refresh or packaging reviewed Pages files.
* [dashboard_slices.py](./dashboard_slices.py)
  Run me when: testing unscored weekly context from approved snapshots.
* [dashboard_trial.py](./dashboard_trial.py)
  Run me when: I project elapsed T6 trial weeks for the weekly dashboard.
* [install_hooks.sh](./install_hooks.sh)
  Run me when: I cloned a repository, or the hooks are missing (check with --check).
* [list_shortcuts.py](./list_shortcuts.py)
  Run me when: I want to review annotated shortcuts in tracked source files.
* [plan_preflight.py](./plan_preflight.py)
  Run me when: I wrote or changed a plan, before its first run, and in CI.
* [prit-01-check.sh](./prit-01-check.sh)
  Run me when: the user says "PR it" or runs /prit, as the first step, and again after you commit, discard or stash.
* [prit-02-push.sh](./prit-02-push.sh)
  Run me when: step 1 of /prit reported a clean tree, and the branch is not on the remote or has new commits.
* [prit-03-open-pr.sh](./prit-03-open-pr.sh)
  Run me when: step 2 of /prit pushed the branch, and you have a PR title and a PR body file.
* [prit-04-merge.sh](./prit-04-merge.sh)
  Run me when: step 3 of /prit opened or found the PR, and the user wants it merged.
* [prit-05-cleanup.sh](./prit-05-cleanup.sh)
  Run me when: step 4 of /prit merged the PR, or the user asks to remove obsolete branches.
* [prit-install-into.sh](./prit-install-into.sh)
  Run me when: I want to add the /prit skill to an existing repository (do it on a branch in that repository).
* [prit-install-user.sh](./prit-install-user.sh)
  Run me when: I want /prit in every repository on this machine, and after I change the skill.
* [prit-lib.sh](./prit-lib.sh)
  Run me when: never directly. The prit-*.sh scripts source it.
* [provisional_capture.py](./provisional_capture.py)
  Run me when: I acquire the approved provisional-domain source batch.
* [provisional_gfz.py](./provisional_gfz.py)
  Run me when: I qualify archived GFZ nowcast Kp from local WDC files.
* [provisional_gpr.py](./provisional_gpr.py)
  Run me when: I compare local provisional daily GPR weekly means.
* [provisional_shadow.py](./provisional_shadow.py)
  Run me when: I capture one approved private provisional shadow slot.
* [provisional_study.py](./provisional_study.py)
  Run me when: I compare the new fast provisional domains with the retained study.
* [provisional_ucdp.py](./provisional_ucdp.py)
  Run me when: I compare provisional UCDP Candidate weekly event counts.
* [provisional_vintages.py](./provisional_vintages.py)
  Run me when: I compare the eight dated GPR archive vintages with current values.
* [resilience_dashboard.py](./resilience_dashboard.py)
  Run me when: I rebuild the public HTML sample from the cleared weekly series.
* [resilience_study.py](./resilience_study.py)
  Run me when: I replay the private 2026 resilience experiment from local evidence.
* [secret_guard.py](./secret_guard.py)
  Run me when: before a commit or a push (the hooks do it), in CI, before a merge, or to audit a repository for secrets.
* [shadow_capture.py](./shadow_capture.py)
  Run me when: an authorized finite private shadow slot is due.
* [validation_holdout.py](./validation_holdout.py)
  Run me when: I run the sealed 2026 retrospective validation study.

<!-- END GENERATED INDEX -->
