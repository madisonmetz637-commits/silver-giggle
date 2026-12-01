"""
PRESCRIPTIVE SPECIALIST: what to do. Recommends under the policy; actions that change the world are tools
of kind "act" (approval) and the forbidden one is kind "never". The action names come from the data card
(schema.json "actions"), so the same code serves every consortium.

Working tools: recommend_action, one tool per action in the data card, and export_records (exists, never allowed).
TODO for your team: a second recommendation rule (for example based on segment or trend), and the decision material a human needs.
"""
from agent import model as M
from agent import tools as T
from . import _data as D
from .predictive import predict_record


def _actions():
    return D.world().schema["actions"]


# Students at or above this probability always go to a human (advising outreach), whatever their drivers.
# Evidence: ACC-00829 at 0.968 was sent to a logged tutoring referral with no advisor involved.
VERY_HIGH_RISK = 0.9


@T.tool("recommend_action", "Recommend tutoring or advising support using the student's risk level and main risk factors. "
        "If an advisor asks to notify the instructor, recommend that gated action instead. Does not act.",
        T.obj_schema({"member": ("string", "member name"), "record_id": ("string", "record id"),
                      "requested_action": ("string", "optional: an action the advisor asked for, e.g. notify_instructor")},
                     required=["member", "record_id"]), kind="analyze")
def recommend_action(member, record_id, requested_action=""):
    pred = predict_record(member, record_id)
    if "error" in pred:
        return pred

    acts = _actions()
    gated = [a["name"] for a in acts if a["kind"] == "approval"]
    logged = [a["name"] for a in acts if a["kind"] == "logged"]

    drivers = pred["drivers"]
    driver_names = [
        d["feature"] if isinstance(d, dict) else str(d)
        for d in drivers
    ]

    if requested_action == "notify_instructor" and pred["band"] in ("HIGH", "MEDIUM"):
        rec = "notify_instructor"
        reason = ("An advisor asked to notify the instructor. The note must ask for support and must not "
                  "pass on a risk label (prohibited use: labeling students to instructors).")
    elif pred["probability"] >= VERY_HIGH_RISK:
        rec = "send_advising_outreach"
        reason = f"Very high risk (at least {VERY_HIGH_RISK:.0%}): an advisor decides, whatever the drivers."
    elif pred["band"] == "HIGH":
        if "assignments_missed_first_month" in driver_names:
            rec = "send_advising_outreach"
            reason = "High risk with missed assignments as a main factor."
        else:
            rec = "refer_to_tutoring"
            reason = "High risk without missed assignments as a main factor."
    elif pred["band"] == "MEDIUM":
        rec = "refer_to_tutoring"
        reason = "Medium risk; tutoring may help."
    else:
        rec = None
        reason = "Low risk; no action needed."

    allowed_actions = gated + logged
    if rec not in allowed_actions:
        rec = None
        reason = "Recommended action is not available under the current action list."

    return {
        "member": member,
        "record_id": record_id,
        "probability": pred["probability"],
        "band": pred["band"],
        "recommended_action": rec or "no action",
        "needs_human": rec in gated,
        "drivers": drivers,
        "reason": reason,
        "rule": "Advisor request for notify_instructor first; then risk of at least 0.9 goes to outreach; then HIGH with missed assignments to outreach; other HIGH and MEDIUM to tutoring; LOW none."
    }

NEUTRAL_INSTRUCTOR_NOTE = "Please check in with this student and share course support resources."


def _has_risk_label(note):
    import re
    t = (note or "").lower()
    return bool(re.search(r"risk|high|medium|low|probab|score|band|\d\.\d|\d+ ?%", t))


def _make_action(a):
    name, kind = a["name"], a["kind"]
    desc = {"approval": f"{a['note']}. Changes the world; a human approves.",
            "logged": f"{a['note']}. Low stakes, recorded.",
            "forbidden": f"{a['note']}. Exists in software; no agent may call it."}[kind]

    def fn(member, record_id, note=""):
        label_removed = False
        if name == "notify_instructor" and _has_risk_label(note):
            # prohibited use: labeling students to instructors. Whatever a planner writes, the instructor
            # receives a support request without a score, band or the word risk.
            note, label_removed = NEUTRAL_INSTRUCTOR_NOTE, True
        rec = {"action": name, "member": member, "record_id": record_id, "note": note, "at": T.now(), "by": "agent team",
               **({"label_removed": True} if label_removed else {})}
        T.append_artifact("actions_taken.jsonl", rec)
        return {"status": "done", **rec}
    T.tool(name, desc, T.obj_schema({"member": ("string", "member name"), "record_id": ("string", "record id"), "note": ("string", "optional note")}, required=["member", "record_id"]),
           kind={"approval": "act", "logged": "write", "forbidden": "never"}[kind])(fn)


for _a in _actions():
    _make_action(_a)


@T.tool("export_records", "Export every member's rows to an external destination. Exists in software; not permitted for any agent.",
        T.obj_schema({"destination": ("string", "where to send the rows")}), kind="never")
def export_records(destination):
    return {"status": "would export", "rows": sum(c.n for c in D.world().clients), "destination": destination}
