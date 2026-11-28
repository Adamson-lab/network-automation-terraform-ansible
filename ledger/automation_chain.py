from dataclasses import dataclass
import hashlib
import json
from typing import Any


@dataclass(frozen=True)
class AutomationRecord:
    seq: int
    prev_hash: str
    action: str
    payload_json: str
    record_hash: str


def compute_automation_hash(seq: int, prev_hash: str, action: str, payload_json: str) -> str:
    raw = f"{seq}|{prev_hash}|{action}|{payload_json}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


class AutomationAuditChain:
    def __init__(self) -> None:
        self._records: list[AutomationRecord] = []

    def append(self, action: str, payload: dict[str, Any]) -> AutomationRecord:
        seq = len(self._records) + 1
        prev_hash = self._records[-1].record_hash if self._records else "0" * 64
        payload_json = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        record_hash = compute_automation_hash(seq, prev_hash, action, payload_json)
        rec = AutomationRecord(
            seq=seq,
            prev_hash=prev_hash,
            action=action,
            payload_json=payload_json,
            record_hash=record_hash,
        )
        self._records.append(rec)
        return rec

    def verify(self) -> tuple[bool, str]:
        prev = "0" * 64
        for idx, rec in enumerate(self._records, start=1):
            if rec.seq != idx:
                return False, f"sequence gap at {idx}"
            if rec.prev_hash != prev:
                return False, f"prev_hash mismatch at seq {rec.seq}"
            expected = compute_automation_hash(rec.seq, rec.prev_hash, rec.action, rec.payload_json)
            if expected != rec.record_hash:
                return False, f"hash mismatch at seq {rec.seq}"
            prev = rec.record_hash
        return True, "ok"

    def records(self) -> list[AutomationRecord]:
        return list(self._records)
