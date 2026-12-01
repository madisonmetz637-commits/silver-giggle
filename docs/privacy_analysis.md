# Privacy analysis

## What the federation protects
Student rows never leave their department. The loader builds one client per department from that department's own CSV (`fl/consortium.py`, load_world), and `run_federation.py` trains each client only on its own rows; only model updates are aggregated. The coordinator holds `neutral_eval.csv` (1,600 consented, de-identified rows, 400 per department) for evaluation only. Features are standardized with the reference means and standard deviations agreed in the data card, so no department shares its raw statistics. FERPA and department autonomy are the reasons pooling is not allowed.

The agent layer adds two protections on top: record-level tools work only for Accounting (`governance/agent_policy.json`, record_level_members), and no failure rate is reported for any group under 10 students (`config.py`, MIN_CELL_SIZE), because Real Estate has only 140 students and some months with as few as 7.

## What it does not protect (Week 6)
- **Updates can leak.** A model update reflects the students it was trained on. Real Estate's update comes from only 140 students, so it says more about each one than Accounting's update from 2,200.
- **A department can poison the model.** We ran a boost attack from Marketing: with mean aggregation the global accuracy fell to 0.304. The gate caught it (BLOCKED), but nothing stops the attempt itself.
- **The coordinator sees updates** unless secure aggregation is on. It is on in our charter.
- **Membership inference** against the final model is still possible; DP noise reduces it but does not remove it.
- **The neutral evaluation set** is held by the coordinator in one place; it is de-identified and consented, but it is a pooled table.

## The control we implemented and its measured cost
Charter v1.1 (`governance/federation_policy.json`): secure aggregation on, DP noise multiplier 0.3, update clipping at 2.0, mean aggregation. Accuracy on the neutral evaluation set after 15 rounds, with the leakage controls in place (runs of `python run_federation.py` with only dp_noise_multiplier changed):

| DP noise | Overall | Accounting | Business Analytics | Marketing | Real Estate | Gate |
|---|---|---|---|---|---|---|
| 0.0 | 0.754 | 0.750 | 0.745 | 0.738 | 0.785 | PASS |
| **0.3 (our charter)** | **0.740** | **0.720** | **0.735** | **0.738** | **0.767** | **PASS** |
| 1.0 | 0.680 | 0.672 | 0.685 | 0.685 | 0.677 | PASS, exactly on the 0.68 floor |

Cost of our setting (0.3 against no noise): overall 0.014; Accounting 0.030, Business Analytics 0.010, Marketing 0.000, Real Estate 0.018. Accounting pays the most, and it is the department the agent acts on. Noise of 1.0 would cost 0.074 overall and 0.108 at Real Estate and leaves no margin above the floor, so it is not a usable setting.

Robust aggregation was also measured. Under the same boost attack, trimmed_mean recovered accuracy from 0.304 to 0.667, but trimmed mean cannot run with secure aggregation on, because the coordinator must see individual updates to trim them. Therefore the charter keeps secure aggregation and relies on the gate to block a poisoned model, rather than robust aggregation that would expose every department's update.

## Residual risk and who accepts it
Remaining risk: a department could still attempt poisoning (blocked only after training, by the gate); Real Estate's small update remains easier to link to students than the others; membership inference is reduced, not removed. The consortium steering committee (one seat per department and one student representative, per the charter) accepts this residual risk, with Real Estate's seat explicitly agreeing to the noise level because its students are the most exposed. The Governance and CI owner reviews the charter each term and reruns this table before any change to the noise level.
