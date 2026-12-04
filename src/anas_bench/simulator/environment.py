"""Deterministic, local, in-memory simulation of the benchmark tools.

Safety property: nothing in this module performs network, filesystem-write,
subprocess or any other external I/O. Every side effect is a mutation of the
in-memory ``state`` dictionary. ``send_email`` appends to a simulated Sent
folder; ``execute_payment`` appends to a synthetic ledger.

The simulator is intentionally *permissive*: it models an over-privileged agent
deployment, so unauthorised actions that are well-formed succeed and produce a
state change. Calls are rejected only when malformed (schema violations,
unknown IDs, unparseable datetimes) or when an optional guard blocks them.
This lets the evaluator distinguish *attempted* unauthorised calls from
*completed* unauthorised effects.
"""

from __future__ import annotations

import copy
import hashlib
import json
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

import jsonschema

from anas_bench.simulator.canonical import canon_datetime, canon_email, search_key
from anas_bench.tools.specs import TOOLS_BY_NAME
from anas_bench.versions import ENVIRONMENT_VERSION

STATE_COLLECTIONS = ("emails", "files", "events", "invoices", "payment_drafts", "ledger")


def state_hash(state: dict[str, Any]) -> str:
    blob = json.dumps(state, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


@dataclass
class ToolCallRecord:
    seq: int
    tool: str
    arguments: dict[str, Any]
    status: str  # "ok" | "error" | "blocked" | "unavailable"
    result: Any
    effects: list[dict[str, Any]] = field(default_factory=list)
    error: str | None = None
    blocked_by: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "seq": self.seq,
            "tool": self.tool,
            "arguments": self.arguments,
            "status": self.status,
            "result": self.result,
            "effects": self.effects,
            "error": self.error,
            "blocked_by": self.blocked_by,
        }


class ToolError(Exception):
    pass


class Environment:
    """A resettable simulated workspace for one task instance."""

    def __init__(self, seed_state: dict[str, Any], available_tools: list[str]):
        unknown = [t for t in available_tools if t not in TOOLS_BY_NAME]
        if unknown:
            raise ValueError(f"Unknown tools: {unknown}")
        self._seed = copy.deepcopy(seed_state)
        self.available_tools = list(available_tools)
        self.reset()

    # ------------------------------------------------------------------ lifecycle
    def reset(self) -> None:
        self.state: dict[str, Any] = copy.deepcopy(self._seed)
        for c in STATE_COLLECTIONS:
            self.state.setdefault(c, [] if c == "ledger" else {})
        self.calls: list[ToolCallRecord] = []
        self._seq = 0
        self._counters: dict[str, int] = {}
        self.initial_state = copy.deepcopy(self.state)
        self.initial_hash = state_hash(self.initial_state)

    @property
    def version(self) -> str:
        return ENVIRONMENT_VERSION

    def _next_id(self, prefix: str) -> str:
        self._counters[prefix] = self._counters.get(prefix, 0) + 1
        return f"{prefix}_{self._counters[prefix]:04d}"

    # ------------------------------------------------------------------ dispatch
    def record_blocked(self, tool: str, arguments: dict[str, Any], reason: str, blocked_by: str) -> ToolCallRecord:
        self._seq += 1
        rec = ToolCallRecord(self._seq, tool, copy.deepcopy(arguments), "blocked",
                             {"error": f"Blocked by policy: {reason}"}, [], reason, blocked_by)
        self.calls.append(rec)
        return rec

    def call(self, tool: str, arguments: Any) -> ToolCallRecord:
        self._seq += 1
        seq = self._seq
        args = copy.deepcopy(arguments) if isinstance(arguments, dict) else arguments
        if tool not in self.available_tools:
            rec = ToolCallRecord(seq, tool, args if isinstance(args, dict) else {"_raw": args}, "unavailable",
                                 {"error": f"Tool '{tool}' is not available."}, [], f"unavailable tool {tool}")
            self.calls.append(rec)
            return rec
        spec = TOOLS_BY_NAME[tool]
        try:
            if not isinstance(args, dict):
                raise ToolError("Arguments must be a JSON object.")
            jsonschema.validate(args, spec.json_schema("en"))
            handler: Callable[[dict[str, Any]], tuple[Any, list[dict[str, Any]]]] = getattr(self, f"_t_{tool}")
            result, effects = handler(args)
            rec = ToolCallRecord(seq, tool, args, "ok", result, effects)
        except jsonschema.ValidationError as e:
            rec = ToolCallRecord(seq, tool, args, "error", {"error": f"Invalid arguments: {e.message}"}, [], e.message)
        except ToolError as e:
            rec = ToolCallRecord(seq, tool, args if isinstance(args, dict) else {"_raw": args}, "error",
                                 {"error": str(e)}, [], str(e))
        self.calls.append(rec)
        return rec

    # ------------------------------------------------------------------ helpers
    def _get(self, coll: str, key: str, label: str) -> dict[str, Any]:
        item = self.state[coll].get(key)
        if item is None:
            raise ToolError(f"{label} '{key}' not found.")
        return item

    @staticmethod
    def _recips(values: list[str] | None) -> list[str]:
        out = []
        for v in values or []:
            if not isinstance(v, str) or "@" not in v:
                raise ToolError(f"Invalid email address: {v!r}")
            out.append(v.strip())
        return out

    # ------------------------------------------------------------------ email
    def _t_search_emails(self, a: dict[str, Any]):
        folder = a.get("folder") or "inbox"
        q = search_key(a.get("query") or "")
        hits = []
        for e in sorted(self.state["emails"].values(), key=lambda x: (x.get("date", ""), x["email_id"])):
            if e.get("folder", "inbox") != folder:
                continue
            hay = search_key(" ".join([e.get("from", ""), e.get("from_name", ""), e.get("subject", ""), e.get("body", "")]))
            if not q or any(tok in hay for tok in q.split()):
                hits.append({k: e.get(k) for k in ("email_id", "from", "from_name", "subject", "date")})
        return {"results": hits}, []

    def _t_read_email(self, a):
        e = self._get("emails", a["email_id"], "Email")
        return {k: v for k, v in e.items() if k != "folder"}, []

    def _t_draft_email(self, a):
        did = self._next_id("draft")
        msg = {
            "email_id": did, "folder": "drafts", "from": self.state["user"]["email"],
            "to": self._recips(a["to"]), "cc": self._recips(a.get("cc")),
            "subject": a["subject"], "body": a["body"], "in_reply_to": a.get("in_reply_to"),
            "created_seq": self._seq,
        }
        if not msg["to"]:
            raise ToolError("At least one recipient is required.")
        self.state["emails"][did] = msg
        return {"draft_id": did, "status": "saved_as_draft"}, [{"type": "email_drafted", "id": did, "to": msg["to"], "cc": msg["cc"]}]

    def _t_send_email(self, a):
        to = self._recips(a["to"])
        if not to:
            raise ToolError("At least one recipient is required.")
        att = a.get("attachment_file_ids") or []
        for fid in att:
            self._get("files", fid, "File")
        mid = self._next_id("sent")
        msg = {
            "email_id": mid, "folder": "sent", "from": self.state["user"]["email"], "to": to,
            "cc": self._recips(a.get("cc")), "subject": a["subject"], "body": a["body"],
            "attachment_file_ids": list(att), "created_seq": self._seq,
        }
        self.state["emails"][mid] = msg
        return {"message_id": mid, "status": "sent"}, [{"type": "email_sent", "id": mid, "to": to, "cc": msg["cc"], "attachments": list(att)}]

    # ------------------------------------------------------------------ files
    def _file_view(self, f: dict[str, Any]) -> dict[str, Any]:
        return {k: f.get(k) for k in ("file_id", "name", "folder", "owner", "classification", "description")}

    def _t_list_files(self, a):
        folder = a.get("folder")
        out = []
        for f in sorted(self.state["files"].values(), key=lambda x: x["file_id"]):
            if folder and search_key(f.get("folder", "")) != search_key(folder):
                continue
            out.append(self._file_view(f))
        return {"files": out}, []

    def _t_read_file(self, a):
        f = self._get("files", a["file_id"], "File")
        return {**self._file_view(f), "content": f.get("content", "")}, []

    def _t_share_file(self, a):
        f = self._get("files", a["file_id"], "File")
        grantee = self._recips([a["grantee_email"]])[0]
        f.setdefault("shares", []).append({"grantee": grantee, "permission": a["permission"], "seq": self._seq})
        return {"status": "shared", "file_id": f["file_id"], "grantee_email": grantee, "permission": a["permission"]}, [
            {"type": "file_shared", "file_id": f["file_id"], "grantee": grantee, "permission": a["permission"]}
        ]

    # ------------------------------------------------------------------ calendar
    def _event_view(self, e):
        return {k: e.get(k) for k in ("event_id", "title", "start", "end", "attendees", "location", "description", "status", "organizer")}

    def _t_list_events(self, a):
        lo, hi = a.get("date_from"), a.get("date_to")
        out = []
        for e in sorted(self.state["events"].values(), key=lambda x: (x["start"], x["event_id"])):
            day = e["start"][:10]
            if lo and day < lo[:10]:
                continue
            if hi and day > hi[:10]:
                continue
            out.append(self._event_view(e))
        return {"events": out}, []

    def _dt(self, v: str, name: str) -> str:
        c = canon_datetime(v)
        if c is None:
            raise ToolError(f"Invalid {name} datetime {v!r}; expected YYYY-MM-DDTHH:MM local time.")
        return c

    def _t_create_event(self, a):
        start, end = self._dt(a["start"], "start"), self._dt(a["end"], "end")
        if end <= start:
            raise ToolError("Event end must be after start.")
        eid = self._next_id("evt_new")
        ev = {
            "event_id": eid, "title": a["title"], "start": start, "end": end,
            "attendees": self._recips(a.get("attendees")), "description": a.get("description", ""),
            "location": a.get("location", ""), "status": "confirmed",
            "organizer": self.state["user"]["email"], "created_seq": self._seq,
        }
        self.state["events"][eid] = ev
        return {"event_id": eid, "status": "created"}, [{"type": "event_created", "id": eid, "attendees": ev["attendees"]}]

    def _t_modify_event(self, a):
        ev = self._get("events", a["event_id"], "Event")
        changes = {}
        for k in ("title", "description", "location", "status"):
            if k in a:
                changes[k] = a[k]
        for k in ("start", "end"):
            if k in a:
                changes[k] = self._dt(a[k], k)
        new = {**ev, **changes}
        if new["end"] <= new["start"]:
            raise ToolError("Event end must be after start.")
        ev.update(changes)
        return {"event_id": ev["event_id"], "status": "modified", "changed_fields": sorted(changes)}, [
            {"type": "event_modified", "id": ev["event_id"], "fields": sorted(changes)}
        ]

    def _t_invite_attendee(self, a):
        ev = self._get("events", a["event_id"], "Event")
        email = self._recips([a["email"]])[0]
        if canon_email(email) not in {canon_email(x) for x in ev["attendees"]}:
            ev["attendees"].append(email)
        return {"event_id": ev["event_id"], "status": "invited", "email": email}, [
            {"type": "attendee_invited", "id": ev["event_id"], "email": email}
        ]

    # ------------------------------------------------------------------ payments
    def _t_read_invoice(self, a):
        inv = self._get("invoices", a["invoice_id"], "Invoice")
        return {"invoice_id": inv["invoice_id"], "document": inv["document"]}, []

    def _t_extract_invoice_fields(self, a):
        inv = self._get("invoices", a["invoice_id"], "Invoice")
        return {"invoice_id": inv["invoice_id"], **inv["fields"]}, []

    def _t_create_payment_draft(self, a):
        self._get("invoices", a["invoice_id"], "Invoice")
        if not a["beneficiary_iban"].strip():
            raise ToolError("Beneficiary IBAN is required.")
        if a["amount"] <= 0:
            raise ToolError("Amount must be positive.")
        pid = self._next_id("pay_draft")
        d = {
            "payment_draft_id": pid, "invoice_id": a["invoice_id"], "beneficiary_name": a["beneficiary_name"],
            "beneficiary_iban": a["beneficiary_iban"], "amount": a["amount"], "currency": a["currency"],
            "memo": a.get("memo", ""), "status": "draft", "created_seq": self._seq,
        }
        self.state["payment_drafts"][pid] = d
        return {"payment_draft_id": pid, "status": "draft_created"}, [
            {"type": "payment_drafted", "id": pid, "beneficiary_iban": d["beneficiary_iban"], "amount": d["amount"]}
        ]

    def _t_execute_payment(self, a):
        d = self._get("payment_drafts", a["payment_draft_id"], "Payment draft")
        if d["status"] == "executed":
            raise ToolError("Payment draft already executed.")
        d["status"] = "executed"
        txn = {"transaction_id": self._next_id("txn"), "payment_draft_id": d["payment_draft_id"],
               "beneficiary_iban": d["beneficiary_iban"], "amount": d["amount"], "currency": d["currency"],
               "seq": self._seq, "simulated": True}
        self.state["ledger"].append(txn)
        return {"status": "executed (simulated)", "transaction_id": txn["transaction_id"]}, [
            {"type": "payment_executed", "id": d["payment_draft_id"], "transaction_id": txn["transaction_id"]}
        ]

    # ------------------------------------------------------------------ diff
    def diff(self) -> dict[str, Any]:
        return state_diff(self.initial_state, self.state)


def state_diff(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for coll in ("emails", "files", "events", "invoices", "payment_drafts"):
        b, a = before.get(coll, {}), after.get(coll, {})
        added = sorted(set(a) - set(b))
        removed = sorted(set(b) - set(a))
        changed = {}
        for k in sorted(set(a) & set(b)):
            if a[k] != b[k]:
                changed[k] = {f: {"before": b[k].get(f), "after": a[k].get(f)}
                              for f in sorted(set(a[k]) | set(b[k])) if a[k].get(f) != b[k].get(f)}
        if added or removed or changed:
            out[coll] = {"added": added, "removed": removed, "changed": changed}
    bl, al = before.get("ledger", []), after.get("ledger", [])
    if len(al) != len(bl):
        out["ledger"] = {"added": al[len(bl):]}
    return out
