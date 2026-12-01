# Individual contribution statements

One paragraph per person. Each statement is read next to `git log --author="<username>"`, so claim only what the history shows. The "What I built" lines below list each person's commits as of Nov 25; update them after your last commit. The other three parts must be written by each person in their own words.

## Lori, LoriBalian (Descriptive; Governance and CI)
**What I built:** the Step 5 recommendation rule in `specialists/prescriptive.py` (outreach for high-risk students with missed assignments, tutoring otherwise) and the decision material in the approval prompt (`agent/loop.py`, ask_human: risk, band, drivers and reason). [Add the governance and CI files you commit: risk register, monitoring plan, the critical-case rule in `evaluation/run_eval.py`.]
**What I decided:** [a policy or charter line you argued for, and why]
**What I learned:** [your words]
**What I would do differently:** [your words]

## Riley, rileyphipps23 (Diagnostic)
**What I built:** the Step 3 federation results in `docs/model_card.md`: baselines per department, the privacy noise experiment, the floor test that blocked the gate at 0.80, and the limitations section. [Add the files you commit: privacy analysis, the diagnostic questions in the gold set.]
**What I decided:** [for example, keeping one federated model with a 0.62 per-department floor after the 0.80 floor blocked the gate]
**What I learned:** [your words]
**What I would do differently:** [your words]

## Vanessa, vanessaojeda-coogan304-ship-it (Predictive)
**What I built:** the Step 4 tools top_segments_consortium_wide and segment_driver (`specialists/descriptive.py`) with their tests; the governance-question routing and campus system prompt in `coordinator.py`; policy v1.1; the Step 7 planner comparison traces (`artifacts/demo/cross_lens_*.txt`); and the Step 8 gold set expansion to 21 questions. [Add the files you commit: the charter route that ranks drivers at every department.]
**What I decided:** [your words]
**What I learned:** [your words]
**What I would do differently:** [your words]

## Madison, madisonmetz637-commits (Prescriptive; Coordinator)
**What I built:** created the team repository and switched it to campus (`config.py`, both policy files); the leakage controls (`config.py` EXCLUDED_FEATURES and MIN_CELL_SIZE, `fl/consortium.py` apply_leakage_controls); routing fixes for starter questions 1 and 3; adversarial cases adv06 to adv08 with per-question policy overrides in `evaluation/run_eval.py`; policy v1.2; the seeded regression (runs 45563795471 and 45564070903); and the model card updates after the leakage fix. [Add the files you commit: the very-high-risk and instructor-note rules, approval design, agent card.]
**What I decided:** [for example, lowering the call budget to 10 and raising the model floor to 0.70 in policy v1.2, and why]
**What I learned:** [your words]
**What I would do differently:** [your words]

AI assistance: parts of the work above were drafted with AI help and then run, checked and edited by the team (README, Use of AI assistants). Say in your own paragraph which parts of your work this applies to.
