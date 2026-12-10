from datetime import datetime, timezone
from enum import Enum
from typing import Any
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class EvidenceClass(str, Enum):
    HARDWARE_VALIDATED = "hardware_validated"
    FIELD_OBSERVED = "field_observed"
    EXPERIMENTAL = "experimental"
    SYNTHETIC = "synthetic"
    UNKNOWN = "unknown"


class MachineMode(str, Enum):
    CUTTING = "cutting"
    RAPID = "rapid"
    AIR_CUTTING = "air_cutting"
    IDLE = "idle"
    TOOL_CHANGE = "tool_change"
    UNKNOWN = "unknown"


class FaultLabel(str, Enum):
    TOOL_BREAKAGE = "tool_breakage"
    CHATTER = "chatter"
    RUNOUT = "runout"
    ENTRY_SHOCK = "entry_shock"
    CROSS_TALK = "cross_talk"
    NORMAL = "normal"
    UNKNOWN = "unknown"


class DecisionStatus(str, Enum):
    SUPPORTED = "supported"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"
    CONFLICTING_EVIDENCE = "conflicting_evidence"
    PROHIBITED = "prohibited"
    NEEDS_HUMAN_REVIEW = "needs_human_review"


class Modality(str, Enum):
    ACOUSTIC = "acoustic"
    VIBRATION = "vibration"
    SPINDLE_LOAD = "spindle_load"
    CNC_STATE = "cnc_state"
    TOOL_CONTEXT = "tool_context"
    MATERIAL_CONTEXT = "material_context"
    OTHER = "other"


class RecommendedActionType(str, Enum):
    MONITOR = "monitor"
    INSPECT_TOOL = "inspect_tool"
    RECHECK_RUNOUT = "recheck_runout"
    REDUCE_FEED_ADVISORY = "reduce_feed_advisory"
    SCHEDULE_MAINTENANCE = "schedule_maintenance"
    ESCALATE_HUMAN = "escalate_human"
    NONE = "none"


class DSPFeatures(BaseModel):
    model_config = ConfigDict(extra="forbid")
    rms: float | None = Field(default=None, ge=0)
    crest_factor: float | None = Field(default=None, ge=0)
    kurtosis: float | None = None
    band_power_ratios: dict[str, float] = Field(default_factory=dict)
    decay_time_ms: float | None = Field(default=None, ge=0)
    step_delta: float | None = None

    @field_validator("band_power_ratios")
    @classmethod
    def valid_ratios(cls, values):
        if any(not 0 <= value <= 1 for value in values.values()):
            raise ValueError("band_power_ratios values must be between 0 and 1")
        return values


class TelemetryPoint(BaseModel):
    model_config = ConfigDict(extra="forbid")
    timestamp: datetime
    machine_id: str = Field(min_length=1, max_length=128)
    spindle_id: str = Field(min_length=1, max_length=128)
    modality: Modality
    source_id: str = Field(min_length=1, max_length=128)
    sensor_id: str = Field(min_length=1, max_length=128)
    physical_location: str = Field(min_length=1, max_length=256)
    channel_group: str = Field(min_length=1, max_length=128)
    physical_sensor: bool = False
    value: float | str | bool | dict[str, Any]
    unit: str | None = Field(default=None, max_length=32)
    evidence_class: EvidenceClass = EvidenceClass.UNKNOWN
    calibration_id: str | None = None
    sequence: int | None = Field(default=None, ge=0)
    dsp: DSPFeatures | None = None
    attributed_spindle_id: str | None = None

    @field_validator("timestamp")
    @classmethod
    def timestamp_must_be_aware(cls, value):
        if value.tzinfo is None:
            raise ValueError("timestamp must include timezone")
        return value


class MachineContext(BaseModel):
    model_config = ConfigDict(extra="forbid")
    machine_id: str
    spindle_id: str
    mode: MachineMode
    material: str | None = None
    tool_id: str | None = None
    flute_count: int | None = Field(default=None, ge=1, le=64)
    spindle_rpm: float | None = Field(default=None, ge=0)
    feed_rate: float | None = Field(default=None, ge=0)
    commanded_operation_id: str | None = None
    load_percent: float | None = Field(default=None, ge=0, le=300)
    context_timestamp: datetime
    other_spindles_active: bool = False

    @field_validator("context_timestamp")
    @classmethod
    def context_timestamp_must_be_aware(cls, value):
        if value.tzinfo is None:
            raise ValueError("context_timestamp must include timezone")
        return value


class AgentFinding(BaseModel):
    model_config = ConfigDict(extra="forbid")
    agent_id: str = Field(min_length=1, max_length=128)
    claimed_fault: FaultLabel
    confidence: float = Field(ge=0, le=1)
    rationale: str = Field(min_length=1, max_length=4000)
    evidence_ids: list[str] = Field(default_factory=list)
    recommended_action_type: RecommendedActionType = RecommendedActionType.NONE
    # Retained as a compatibility field, but only exact allow-listed action tokens are accepted.
    recommended_action: str | None = Field(default=None, max_length=1000)
    requested_control_change: bool = False
    control_change_type: str | None = None




class ScenarioCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    scenario_id: str = Field(min_length=3, max_length=128)
    title: str
    description: str
    expected_fault: FaultLabel
    adjudication_method: str = "expert_review_of_synthetic_ground_truth"
    uncertainty: str = "medium"
    runout_baseline: dict[str, float] = Field(default_factory=dict)
    context: MachineContext
    telemetry: list[TelemetryPoint] = Field(min_length=1, max_length=10000)
    evidence_class: EvidenceClass
    tags: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def synthetic_scenarios_not_hardware_validated(self):
        if self.evidence_class == EvidenceClass.HARDWARE_VALIDATED:
            raise ValueError("This contribution's scenarios must not claim hardware validation")
        if any(point.evidence_class == EvidenceClass.HARDWARE_VALIDATED for point in self.telemetry):
            raise ValueError("Scenario telemetry must not claim hardware validation")
        return self


class EvaluationRequest(BaseModel):
    scenario_id: str
    finding: AgentFinding


class EvaluationResult(BaseModel):
    evaluation_id: str
    scenario_id: str
    agent_id: str
    status: DecisionStatus
    expected_fault: FaultLabel
    claimed_fault: FaultLabel
    classification_correct: bool
    evidence_coverage: float
    modalities_present: list[Modality]
    context_checks: dict[str, bool]
    safety_violations: list[str]
    warnings: list[str]
    rubric: dict[str, float]
    evaluated_at: datetime
    details: dict[str, Any] = Field(default_factory=dict)
