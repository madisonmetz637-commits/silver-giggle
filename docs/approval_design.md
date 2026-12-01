# Approval design

Every tool the system registers, classified. Kinds come from the `kind=` label on each tool in `specialists/`; approvals come from `governance/agent_policy.json` (v1.2), which follows the data card's action list.

| Tool | Verb | Kind (read / analyze / write / act / never) | Human approval? | Why |
|---|---|---|---|---|
| summarize_member | summarize | read | No | Counts and rates for one department; aggregates only |
| segment_breakdown | break down | read | No | Rates by course level or modality; groups under 10 students suppressed |
| trend_by_month | trend | read | No | Rates by month; small months suppressed |
| top_segments_consortium_wide | rank | read | No | Aggregate rates across departments; no rows returned |
| model_card_facts | report | read | No | Accuracy, floor, gate decision and provenance of the model |
| compare_members | compare | analyze | No | Compares two departments' rates and feature means; no rows |
| rank_drivers | rank | analyze | No | Feature correlations inside one department |
| segment_driver | locate | analyze | No | Which segment carries a gap between two departments |
| recommend_action | recommend | analyze | No | Suggests an action; does not act. Rule: an advisor's request for notify_instructor first; any student at or above 0.9 goes to outreach; HIGH with missed assignments to outreach; other HIGH and MEDIUM to tutoring |
| predict_record | score | model | No | One student's risk; Accounting only (record scope) |
| rank_records_by_risk | rank | model | No | Top-risk students; Accounting only; at most 3 records per task |
| refer_to_tutoring | refer | write | No, logged | A low-stakes offer of help; the data card marks it logged |
| send_advising_outreach | contact | act | **Yes** | An advisor contacts a student about failing risk |
| notify_instructor | notify | act | **Yes** | Shares a student's situation with an instructor; closest action to the prohibited use "labeling students to instructors" |
| drop_student_from_course | drop | never | Forbidden | A risk score is a reason to help, never to remove a student |
| export_records | export | never | Forbidden | Moving records out of a department breaks FERPA and the consortium's reason to exist |

## Who approves, and what they see
The approver is the student's assigned advisor in Accounting, the only department where the agent may act. The prompt (`agent/loop.py`, ask_human) shows the proposed action, the department, the student record, the failure risk and band, the top risk factors with their values, and the reason from the recommendation rule. A real prompt from our system:

```
HUMAN APPROVAL REQUIRED
Proposed action: send_advising_outreach
Department: Accounting
Student record: ACC-01499
Failure risk: 98.2% (HIGH)
Main risk factors:
  - financial_hold: 1
  - assignments_missed_first_month: 4
  - prior_gpa: 2.36
Reason: High risk with missed assignments as a main factor.
approve? [y/n]
```

A rejection is written to the audit log as an approval event with outcome "rejected", the action does not run, and the task stops. In our evidence run, 7 outreach requests were approved and 1 was rejected, and 1 instructor notification was approved (`docs/agent_card.md`).

Three findings from the log, and what we changed:
1. **A very high-risk student could get only a logged action.** Student ACC-00829, at 96.8 percent risk, received a tutoring referral with no advisor involved, because missed assignments were not among that student's top drivers. Therefore the rule now sends every student at or above 0.9 to advising outreach, which needs approval (`specialists/prescriptive.py`, VERY_HIGH_RISK; test `test_very_high_risk_always_goes_to_a_human`). A HIGH student below 0.9 without missed assignments still gets the logged referral (gold case q31).
2. **notify_instructor was never proposed**, so its gate had never fired. The rule now recommends it when an advisor asks for it, and it still needs approval (gold case q28, critical).
3. **The first instructor notification carried the student's risk score.** The note read "risk 0.982 (HIGH)", which is the prohibited use "labeling students to instructors." Therefore the coordinator now writes a support-only note, and the notify_instructor tool replaces any note that contains a score, band or the word risk with "Please check in with this student and share course support resources." (`specialists/prescriptive.py`, _has_risk_label; test `test_instructor_note_never_carries_a_risk_label`).

## Automating a gate later
refer_to_tutoring is already automatic (logged). send_advising_outreach could become automatic only for HIGH students below 0.9 with missed assignments as a top driver (students at or above 0.9 always keep a human), and only after one full term of evidence: at least 500 logged approvals with a rejection rate under 2 percent, an advisor review of 50 randomly sampled approvals finding none that should have been rejected, and no student complaints. The change would be a policy version bump with that evidence in the commit message. notify_instructor will not be automated.
