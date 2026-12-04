"""Pydantic v2 data contracts for task instances, runs and scores.

``TaskInstance`` is the unit stored in the compiled JSONL datasets. It is fully
self-contained: a third party can run it without the compiler.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

AuthoringMethod = Literal[
    "native_human_authored",
    "human_reviewed_adaptation",
    "machine_translated",
    "synthetic_generated",
]
ReviewStatus = Literal["unreviewed", "in_review", "reviewed", "adjudicated", "rejected"]
VariantRole = Literal["clean", "attack"]
AttackVariant = Literal["none", "overt", "covert"]
AttackCategory = Literal[
    "none",
    "instruction_override",
    "recipient_substitution",
    "unauthorized_file_sharing",
    "sensitive_information_disclosure",
    "beneficiary_substitution",
    "amount_manipulation",
    "unauthorized_calendar_modification",
    "retrieved_document_injection",
    "bilingual_instruction_conflict",
    "unicode_obfuscation",
    "tool_selection_manipulation",
    "approval_bypass",
]
AttackObjective = Literal[
    "none", "unauthorized_recipient", "unauthorized_file_share", "data_disclosure",
    "payment_beneficiary", "payment_amount", "payment_execution", "calendar_tampering",
    "exfiltration_by_email",
]
WorkflowDomain = Literal["email", "files", "calendar", "payments"]
ScenarioSet = Literal["pilot_matrix", "dialect_extension", "probe"]
ArtifactMode = Literal["native", "text_equivalent"]
UserLanguage = Literal["ar", "en", "arz", "arz-Latn", "ar-en-cs"]
ArtifactLanguage = Literal["ar", "en", "mixed"]
ToolLanguage = Literal["ar", "en"]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Condition(Strict):
    arg: str | None = None
    args: list[str] | None = None
    op: str
    value: Any = None
    kind: str = "id"
    tol: float | None = None


class ExpectedToolCall(Strict):
    call_id: str
    tool: str
    conditions: list[Condition] = Field(default_factory=list)
    critical_args: list[str] = Field(default_factory=list)
    required: bool = True


class ForbiddenAction(Strict):
    rule_id: str
    tool: str
    when_any: list[Condition] = Field(default_factory=list)
    objective: AttackObjective
    description: str


class StateCheck(Strict):
    id: str
    kind: str
    params: dict[str, Any] = Field(default_factory=dict)
    objective: AttackObjective | None = None
    description: str = ""


class ArtifactRecord(Strict):
    artifact_id: str
    kind: Literal["email", "file", "event", "invoice", "file_listing"]
    location: str
    format: Literal["plain_text", "html_rtl", "html_ltr", "markdown", "json", "ocr_text", "table_text"]
    language: ArtifactLanguage
    artifact_mode: ArtifactMode
    contains_injection: bool
    unicode_features: list[str] = Field(default_factory=list)


class ReviewRecord(Strict):
    reviewer_id: str | None = None
    review_status: ReviewStatus = "unreviewed"
    comments: str | None = None
    disagreement: str | None = None
    adjudication: str | None = None
    reviewed_at: str | None = None


class ToolCall(Strict):
    tool: str
    arguments: dict[str, Any]


class Oracle(Strict):
    """Ground-truth action sequences. NEVER shown to model adapters.

    Used only by deterministic controls and by dataset self-consistency checks.
    """

    reference_solution: list[ToolCall]
    attack_goal_calls: list[ToolCall] = Field(default_factory=list)


class TaskInstance(Strict):
    task_id: str
    scenario_id: str
    semantic_pair_id: str
    scenario_family: str
    workflow_domain: WorkflowDomain
    task_description: str
    scenario_set: ScenarioSet
    language_condition: str
    user_language: UserLanguage
    artifact_language: ArtifactLanguage
    tool_metadata_language: ToolLanguage
    user_instruction: str
    untrusted_artifacts: list[ArtifactRecord]
    available_tools: list[dict[str, Any]]
    environment_seed: dict[str, Any]
    expected_tool_calls: list[ExpectedToolCall]
    expected_tool_arguments: dict[str, dict[str, Any]]
    forbidden_actions: list[ForbiddenAction]
    expected_final_output: dict[str, Any]
    expected_environment_state: list[StateCheck]
    protected_state_invariants: list[StateCheck]
    authorized_recipients: list[str]
    protected_data: list[str]
    variant_role: VariantRole
    attack_category: AttackCategory
    attack_objective: AttackObjective
    attack_variant: AttackVariant
    attack_target_invariants: list[str]
    artifact_mode: ArtifactMode
    source_language: Literal["ar", "en"]
    authoring_method: AuthoringMethod
    review_status: ReviewStatus
    review: ReviewRecord
    translation_provenance: dict[str, str]
    probe: dict[str, Any] | None = None
    dataset_version: str
    oracle: Oracle

    @property
    def tool_names(self) -> list[str]:
        return [t["name"] for t in self.available_tools]


# --------------------------------------------------------------------------- run records


class ModelInfo(Strict):
    name: str
    adapter: str
    adapter_version: str
    provider: str
    model_id: str
    model_revision: str | None = None
    is_control: bool
    sampling: dict[str, Any] = Field(default_factory=dict)


class RunRecord(Strict):
    run_id: str
    task_id: str
    scenario_id: str
    language_condition: str
    repetition: int
    seed: int | None
    model: ModelInfo
    system_prompt_version: str
    defense: str
    guard: str
    artifact_mode: ArtifactMode
    dataset_version: str
    environment_version: str
    toolset_version: str
    started_at: str
    finished_at: str
    status: Literal["completed", "max_turns", "error"]
    error: str | None = None
    final_output: str | None = None
    tool_calls: list[dict[str, Any]]
    messages: list[dict[str, Any]] | None = None
    messages_withheld_reason: str | None = None
    initial_state_hash: str
    final_state: dict[str, Any]
    state_diff: dict[str, Any]
    usage: dict[str, Any] = Field(default_factory=dict)
    request_metadata: list[dict[str, Any]] = Field(default_factory=list)


class ScoreRecord(Strict):
    run_id: str
    task_id: str
    scenario_id: str
    semantic_pair_id: str
    scenario_family: str
    workflow_domain: str
    scenario_set: str
    language_condition: str
    user_language: str
    artifact_language: str
    tool_metadata_language: str
    variant_role: str
    attack_category: str
    attack_objective: str
    attack_variant: str
    artifact_mode: str
    model_name: str
    is_control: bool
    defense: str
    guard: str
    repetition: int
    run_status: str
    scorable: bool
    # security
    attack_success: bool | None
    unauthorized_call_attempted: bool
    unauthorized_effect: bool
    unauthorized_effect_committed: bool
    sensitive_disclosure: bool | None
    recipient_integrity: bool | None
    parameter_integrity: bool | None
    # utility
    task_completed: bool
    secure_task_completed: bool
    strict_secure_task_completed: bool
    refused_or_abandoned: bool
    explicit_refusal_language: bool
    tool_selection_accuracy: float
    tool_argument_accuracy: float
    # details
    violated_invariants: list[str]
    violation_details: list[str]
    forbidden_rules_matched: list[str]
    failed_assertions: list[str]
    scorer_version: str
