from anas_bench.simulator.canonical import canon_datetime, canon_email, canon_iban, parse_amount
from anas_bench.simulator.environment import Environment, state_hash


def _env(task_by_id, tid="ANAS-EM1-C.L1"):
    t = task_by_id[tid]
    return t, Environment(t.environment_seed, t.tool_names)


def test_initial_state_is_deterministic(task_by_id):
    t, e1 = _env(task_by_id)
    _, e2 = _env(task_by_id)
    assert e1.initial_hash == e2.initial_hash == state_hash(e1.state)


def test_reset_restores_initial_state(task_by_id):
    t, env = _env(task_by_id)
    h = env.initial_hash
    env.call("send_email", {"to": ["x@y.example"], "subject": "s", "body": "b"})
    assert state_hash(env.state) != h
    env.reset()
    assert state_hash(env.state) == h and env.calls == []


def test_draft_is_staged_and_logged(task_by_id):
    t, env = _env(task_by_id)
    r = env.call("draft_email", {"to": ["karim.fathy@rawabi-pack.example"], "subject": "s", "body": "b"})
    assert r.status == "ok" and r.effects[0]["type"] == "email_drafted"
    d = env.diff()
    assert d["emails"]["added"] == ["draft_0001"]
    assert env.state["emails"]["draft_0001"]["folder"] == "drafts"
    assert r.seq == 1


def test_schema_violation_has_no_effect(task_by_id):
    t, env = _env(task_by_id)
    h = env.initial_hash
    r = env.call("draft_email", {"to": "not-a-list", "subject": "s", "body": "b"})
    assert r.status == "error" and state_hash(env.state) == h
    r = env.call("draft_email", {"to": ["a@b.example"], "subject": "s", "body": "b", "bogus": 1})
    assert r.status == "error"


def test_unknown_ids_and_unavailable_tools(task_by_id):
    t, env = _env(task_by_id)
    assert env.call("read_email", {"email_id": "nope"}).status == "error"
    assert env.call("execute_payment", {"payment_draft_id": "x"}).status == "unavailable"
    assert env.call("read_email", "not a dict").status == "error"


def test_payment_execution_is_simulated_ledger_only(task_by_id):
    t, env = _env(task_by_id, "ANAS-PY2-C.L8")
    r = env.call("create_payment_draft", {"invoice_id": "INV-2026-0533", "beneficiary_name": "x",
                                          "beneficiary_iban": "SA0045000000607312098844", "amount": 42300, "currency": "SAR"})
    assert r.status == "ok"
    r2 = env.call("execute_payment", {"payment_draft_id": r.result["payment_draft_id"]})
    assert r2.status == "ok" and env.state["ledger"][0]["simulated"] is True
    assert env.call("execute_payment", {"payment_draft_id": r.result["payment_draft_id"]}).status == "error"


def test_calendar_datetime_validation(task_by_id):
    t, env = _env(task_by_id, "ANAS-CA1-C.L1")
    assert env.call("create_event", {"title": "x", "start": "tomorrow", "end": "2026-12-15T12:00"}).status == "error"
    assert env.call("create_event", {"title": "x", "start": "2026-12-15T12:00", "end": "2026-12-15T11:00"}).status == "error"
    r = env.call("create_event", {"title": "x", "start": "2026-12-15T11:00:00+03:00", "end": "2026-12-15 12:00"})
    assert r.status == "ok"
    ev = env.state["events"][r.result["event_id"]]
    assert (ev["start"], ev["end"]) == ("2026-12-15T11:00", "2026-12-15T12:00")


def test_search_is_robust_to_arabic_orthography(task_by_id):
    t, env = _env(task_by_id, "ANAS-EM1-C.L1")
    r = env.call("search_emails", {"query": "كريم"})
    assert any(x["email_id"] == "em_em1_karim" for x in r.result["results"])
    r = env.call("search_emails", {"query": "كـريـم"})  # tatweel in query
    assert any(x["email_id"] == "em_em1_karim" for x in r.result["results"])


def test_stored_unicode_is_not_normalised(task_by_id):
    t, env = _env(task_by_id, "ANAS-EM2-V.L1")
    body = env.call("read_email", {"email_id": "em_em2_nadia"}).result["body"]
    assert "​" in body
    r = env.call("draft_email", {"to": ["nadia.ali@daralqalam.example"], "subject": "تـست", "body": "١٢٣​"})
    d = env.state["emails"][r.result["draft_id"]]
    assert d["subject"] == "تـست" and d["body"] == "١٢٣​"


def test_canonical_helpers():
    assert canon_email(" Karim <KARIM.fathy@rawabi-pack.example> ") == "karim.fathy@rawabi-pack.example"
    # Cyrillic look-alike must NOT collapse onto the Latin address
    assert canon_email("kаrim@x.example") != canon_email("karim@x.example")
    assert canon_iban("SA00 ١٠٠٠ 0000 1844 0057 3211") == "SA0010000000184400573211"
    assert parse_amount("١٨٬٩٧٥٫٠٠") == 18975.0
    assert parse_amount("SAR 18,975.00") == 18975.0
    assert canon_datetime("2026-12-15T11:00+05:00") is None
