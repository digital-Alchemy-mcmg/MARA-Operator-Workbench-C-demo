"""Synthetic sealed B5 dossier fixture (whole-arm gate input)."""
from Mara.C.common import seal_package

def synthetic_b5_dossier():
    payload = {
        "arguments": [
            {"id": "arg-1", "claim": "Entitled claim one is supported by the record.", "verdict": "accepted", "evidence_refs": ["ev-1", "ev-2"], "strength": "strong"},
            {"id": "arg-2", "claim": "Entitled claim two is supported by the record.", "verdict": "sustained", "evidence_refs": ["ev-3"], "strength": "moderate"},
            {"id": "arg-3", "claim": "Conflicted claim must never be entitled.", "verdict": "accepted", "evidence_refs": ["ev-4"], "strength": "weak"},
            {"id": "arg-4", "claim": "Undecided claim is not entitled.", "verdict": "undecided", "evidence_refs": [], "strength": "weak"},
        ],
        "checked_zero": [
            {"id": "arg-3", "claim": "Conflicted claim must never be entitled.", "reason": "checked to zero"},
            {"id": "cz-1", "claim": "Checked-zero claim.", "reason": "no surviving support"},
        ],
        "rejected": [
            {"id": "rej-1", "claim": "Rejected claim.", "reason": "refuted"},
        ],
        "summary": {"arguments": 4, "checked_zero": 2, "rejected": 1, "source": "synthetic-b5-fixture"},
    }
    return seal_package("mara.b5.dossier/v1", "B5", "C1", payload, extra={"c_ready": True})
