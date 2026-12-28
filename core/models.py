"""Data models for FinCouncil."""

from typing import Literal

from pydantic import BaseModel, Field


class ProposalInput(BaseModel):
    """Input describing a business, vendor, or proposal for the AI council."""

    title: str = Field(..., description="Short title for proposal")
    department: str = Field(..., description="Department submitting proposal")
    vendor_name: str = Field(..., description="Vendor submitting proposal")
    amount_usd: float = Field(..., description="Amount requested in USD")
    expected_annual_benefit_usd: float = Field(..., description="Expected annual benefit")
    description: str = Field(..., description="Description of proposal")
    project_years: int = Field(..., description="Project horizon in years")


class FinancialMetrics(BaseModel):
    """Deterministic financial calculation output produced by Python tools."""

    total_cost: float = Field(..., description="Total cost of proposal")
    total_benefit: float = Field(..., description="Total benefit of proposal")
    net_benefit: float = Field(..., description="Net benefit of proposal")
    roi: float = Field(..., description="Return on investment")
    payback_months: float = Field(..., description="Payback period in months")
    npv: float = Field(..., description="Net present value")


class DecisionMemo(BaseModel):
    """Structured decision memo output."""

    decision: Literal["APPROVE", "APPROVE_WITH_CONDITIONS", "REJECT", "ESCALATE"]
    risk_level: Literal["LOW", "MEDIUM", "HIGH"]
    doa_tier: int | str
    needs_human_review: bool
    signoff_reason: str | None = None
    executive_summary: str
    compliance_findings: list[str] = Field(default_factory=list)
    financial_findings: list[str] = Field(default_factory=list)
    market_findings: list[str] = Field(default_factory=list)
    recommended_actions: list[str] = Field(default_factory=list)


class AgentStepTrace(BaseModel):
    """Human-readable log entry of one agent step for UI and CLI display."""

    speaker: str
    step_type: str
    content: str


class CouncilResult(BaseModel):
    """Complete output returned by the AI council for a proposal."""

    proposal: ProposalInput
    memo: DecisionMemo
    trace: list[AgentStepTrace] = Field(default_factory=list)
    run_id: str | None = None