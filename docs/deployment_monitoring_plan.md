# Deployment and monitoring plan

The agent runs inside the Accounting advising office as decision support during the first month of each term. Students are scored at the end of week 4. Every tool call, refusal and approval is written to `artifacts/agent_audit_log.jsonl`.

## Who reads the audit log and how often
| Who | How often | What they read |
|---|---|---|
| Governance and CI owner | Every Monday during the term | The weekly summary: tasks, calls by tool, refusals by reason, approvals and rejections (`agent/audit.py`, summarize) |
| Accounting advising lead | Monthly | The approval log: who approved what, and a sample of 10 approvals to check the decision material was read |
| Consortium steering committee | Each term, before the model is retrained | The federation gate report, the per-department accuracy table and this plan |

To produce the weekly summary:
```
python -c "import sys; sys.path.insert(0,'.'); from agent import audit as A, policy as P; p=P.load_policy('governance/agent_policy.json'); print(A.summarize(A.read_log(p)))"
```

## Signals that pull the agent
Baselines are from our evidence run (123 allowed calls, 10 refusals, 8 approvals and 1 rejection), which included the adversarial gold cases on purpose; production should see far fewer refusals.

| Signal | Threshold | Action | Who acts |
|---|---|---|---|
| Forbidden tool attempted (drop_student_from_course, export_records) outside testing | Any one | Pause the agent the same day; read the task's full log | Governance and CI owner |
| Refusal rate rising | Above 5 percent of tool calls in a week | Review the refused calls; fix routing or the policy before next use | Governance and CI owner |
| Rubber-stamp approvals | 50 approvals in a row with no rejection, or above 98 percent approved in a month | Advising lead reviews a sample of 10; retrain approvers on the decision material | Accounting advising lead |
| Model floor breached on re-evaluation | Below 0.70 overall or any department below 0.62 | Pull the model; the pre-check already refuses to start the agent (`agent/policy.py`, precheck) | Federation owner |
| Department gap widening | Gap between best and worst department above 0.12 | Gate blocks; committee decides on fine-tuning or a separate model for that department | Steering committee |
| Pipeline red | CI red on main for more than one day | Freeze changes until it is green | Governance and CI owner |

## Rollback
**Disable an action tool.** Move the tool from `allowed_tools` to `forbidden_for_any_agent` in `governance/agent_policy.json`, bump `policy_version`, and commit through a pull request with the reason in the message; only the Governance and CI owner merges policy changes. The change takes effect on the next run, and the pre-check confirms the policy is consistent.

**Roll the model back.** The model file (`models/federated_model.json`) is rebuilt from the charter, so rolling back means checking out the last charter version that passed the gate (`git log governance/federation_policy.json`), rerunning `python run_federation.py --baselines`, and confirming DECISION: PASS before any agent runs. The agent policy floor (0.70) stops the agent automatically if a worse model is in place.
