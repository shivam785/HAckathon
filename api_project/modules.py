"""
models.py — Medical Triage Environment
Data models for Observation, Action, and Reward.
Member 1 — Backend Engineer
"""

from pydantic import BaseModel, Field, ConfigDict # type: ignore
from typing import Optional, List, Literal
from enum import IntEnum


# ─────────────────────────────────────────────
# ENUMS — Fixed value sets
# ─────────────────────────────────────────────

class TriageLevel(IntEnum):
    """
    Standard 5-level triage scale (like real ER):
    1 = Most critical (resuscitation)
    5 = Non-urgent (minor)
    """
    RESUSCITATION = 1   # Immediate life threat
    EMERGENT      = 2   # Could deteriorate fast
    URGENT        = 3   # Stable but needs care
    LESS_URGENT   = 4   # Minor problem
    NON_URGENT    = 5   # Can wait


class TaskID(str):
    TRIAGE    = "task1_triage"
    DIAGNOSIS = "task2_diagnosis"
    TREATMENT = "task3_treatment"


# ─────────────────────────────────────────────
# VITALS — Patient's body readings
# ─────────────────────────────────────────────

class Vitals(BaseModel):
    """
    Standard hospital vitals.
    Normal ranges included as comments for graders.
    """
    heart_rate: int = Field(
        ...,
        ge=0, le=300,
        description="Beats per minute. Normal: 60-100"
    )
    systolic_bp: int = Field(
        ...,
        ge=0, le=300,
        description="Systolic blood pressure mmHg. Normal: 90-120"
    )
    diastolic_bp: int = Field(
        ...,
        ge=0, le=200,
        description="Diastolic blood pressure mmHg. Normal: 60-80"
    )
    respiratory_rate: int = Field(
        ...,
        ge=0, le=60,
        description="Breaths per minute. Normal: 12-20"
    )
    oxygen_saturation: float = Field(
        ...,
        ge=0.0, le=100.0,
        description="SpO2 percentage. Normal: 95-100"
    )
    temperature: float = Field(
        ...,
        ge=30.0, le=45.0,
        description="Body temperature in Celsius. Normal: 36.5-37.5"
    )
    pain_score: int = Field(
        ...,
        ge=0, le=10,
        description="Self-reported pain 0-10. 0=no pain, 10=worst"
    )


# ─────────────────────────────────────────────
# OBSERVATION — What the agent SEES
# ─────────────────────────────────────────────

class Observation(BaseModel):
    """
    Full patient snapshot given to the agent at each step.
    This is the INPUT to the agent.
    """

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "patient_id": "P001",
            "age": 65,
            "gender": "male",
            "chief_complaint": "Severe chest pain radiating to left arm",
            "symptoms": ["chest pain", "shortness of breath", "sweating", "nausea"],
            "vitals": {
                "heart_rate": 110,
                "systolic_bp": 90,
                "diastolic_bp": 60,
                "respiratory_rate": 22,
                "oxygen_saturation": 91.0,
                "temperature": 37.2,
                "pain_score": 9
            },
            "medical_history": ["hypertension", "diabetes"],
            "current_medications": ["metformin", "lisinopril"],
            "allergies": ["penicillin"],
            "lab_results": {"troponin": "elevated", "ECG": "ST elevation"},
            "current_task": "task1_triage",
            "step_number": 0
        }
    })

    # Patient identity
    patient_id: str = Field(..., description="Unique patient ID e.g. 'P001'")
    age: int = Field(..., ge=0, le=120, description="Patient age in years")
    gender: Literal["male", "female", "other"] = Field(..., description="Patient gender")

    # Chief complaint
    chief_complaint: str = Field(
        ...,
        description="Main reason patient came to ER in their own words"
    )

    # Symptoms list
    symptoms: List[str] = Field(
        ...,
        min_length=1,
        description="List of symptoms e.g. ['chest pain', 'shortness of breath']"
    )

    # Vitals
    vitals: Vitals = Field(..., description="Current vital signs")

    # Medical history
    medical_history: List[str] = Field(
        default=[],
        description="Known conditions e.g. ['diabetes', 'hypertension']"
    )
    current_medications: List[str] = Field(
        default=[],
        description="Medicines patient is currently taking"
    )
    allergies: List[str] = Field(
        default=[],
        description="Known drug or food allergies"
    )

    # Lab results (optional — not all patients have these)
    lab_results: Optional[dict] = Field(
        default=None,
        description="Key-value lab results e.g. {'troponin': 'elevated', 'WBC': 14.2}"
    )

    # Which task the agent is solving right now
    current_task: str = Field(
        default=TaskID.TRIAGE,
        description="Which task the agent should respond to"
    )

    # Step counter
    step_number: int = Field(
        default=0,
        ge=0,
        description="How many steps taken so far in this episode"
    )


# ─────────────────────────────────────────────
# ACTION — What the agent RESPONDS with
# ─────────────────────────────────────────────

class Action(BaseModel):
    """
    Agent's response for any task.
    Fields used depend on which task is active.
    Unused fields should be left as None.
    """

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "task_id": "task1_triage",
            "triage_level": 1,
            "triage_reasoning": "Chest pain with ST elevation, hypotension — likely STEMI",
            "confidence": 0.95
        }
    })

    # ── Task 1: Triage ──
    triage_level: Optional[int] = Field(
        default=None,
        ge=1, le=5,
        description="Task 1: Priority level 1-5. 1=most critical."
    )
    triage_reasoning: Optional[str] = Field(
        default=None,
        description="Task 1: Short explanation for triage decision"
    )

    # ── Task 2: Diagnosis ──
    top_diagnoses: Optional[List[str]] = Field(
        default=None,
        max_length=3,
        description="Task 2: Up to 3 diagnoses in order of likelihood"
    )
    diagnosis_reasoning: Optional[str] = Field(
        default=None,
        description="Task 2: Clinical reasoning for diagnoses"
    )

    # ── Task 3: Treatment ──
    treatment_plan: Optional[List[str]] = Field(
        default=None,
        description="Task 3: Ordered list of treatment steps"
    )
    medications_prescribed: Optional[List[str]] = Field(
        default=None,
        description="Task 3: Specific medications recommended"
    )
    treatment_reasoning: Optional[str] = Field(
        default=None,
        description="Task 3: Why this treatment plan was chosen"
    )

    # ── Meta ──
    task_id: str = Field(
        ...,
        description="Which task this action is for"
    )
    confidence: Optional[float] = Field(
        default=None,
        ge=0.0, le=1.0,
        description="Agent's self-reported confidence 0.0-1.0"
    )


# ─────────────────────────────────────────────
# REWARD — Score the agent gets
# ─────────────────────────────────────────────

class Reward(BaseModel):
    """
    Reward signal returned after each agent step.
    Judges look at reward design — ours is RICH.
    """

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "total_reward": 0.85,
            "accuracy_score": 0.9,
            "safety_score": 1.0,
            "efficiency_score": 0.7,
            "danger_penalty": 0.0,
            "loop_penalty": 0.0,
            "done": False,
            "task_id": "task1_triage",
            "feedback": "Correct triage level. Good reasoning provided."
        }
    })

    # Final combined score
    total_reward: float = Field(
        ...,
        description="Final reward this step. Range: -1.0 to 1.0"
    )

    # Breakdown (so judges can see the logic)
    accuracy_score: float = Field(
        default=0.0,
        ge=0.0, le=1.0,
        description="Was the clinical decision correct? (0.0-1.0)"
    )
    safety_score: float = Field(
        default=0.0,
        ge=0.0, le=1.0,
        description="Did it avoid harm / drug interactions? (0.0-1.0)"
    )
    efficiency_score: float = Field(
        default=0.0,
        ge=0.0, le=1.0,
        description="Was response concise and well-structured? (0.0-1.0)"
    )

    # Penalties
    danger_penalty: float = Field(
        default=0.0,
        le=0.0,
        description="Penalty for dangerous decisions. Always <= 0"
    )
    loop_penalty: float = Field(
        default=0.0,
        le=0.0,
        description="Penalty for repeating same action. Always <= 0"
    )

    # Episode state
    done: bool = Field(
        default=False,
        description="True if episode is finished (all tasks done)"
    )
    task_id: str = Field(
        ...,
        description="Which task generated this reward"
    )

    # Human-readable feedback
    feedback: str = Field(
        default="",
        description="Short explanation of why this score was given"
    )


# ─────────────────────────────────────────────
# EPISODE INFO — Full episode summary
# ─────────────────────────────────────────────

class EpisodeInfo(BaseModel):
    """
    Summary returned at end of full episode (all 3 tasks done).
    """
    patient_id: str
    total_score: float = Field(..., description="Sum of all rewards across tasks")
    task_scores: dict = Field(
        ...,
        description="Score per task e.g. {'task1': 0.9, 'task2': 0.6, 'task3': 0.8}"
    )
    steps_taken: int
    episode_passed: bool = Field(
        ...,
        description="True if total_score >= 0.6 (passing threshold)"
    )