from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .common import RiskClass, canonical_digest


class HandshakeStatus(str, Enum):
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"


class WebMCPToolDescriptor(BaseModel):
    """A provider-declared browser capability consumed by Just Algo.

    This is a stable PCE contract around the changing WebMCP wire API. It
    describes a capability; it does not authorize or execute it.
    """

    name: str
    description: str
    origin: str
    version: str = "0.0.0"
    input_schema: dict[str, Any] = Field(default_factory=dict)
    output_schema: dict[str, Any] = Field(default_factory=dict)
    effects: list[str] = Field(default_factory=list)
    risk_class: RiskClass = RiskClass.R0_INFORMATIONAL
    reversible: bool = False
    user_visible: bool = True

    model_config = ConfigDict(extra="forbid", frozen=True)

    @model_validator(mode="after")
    def require_contract_shape(self) -> WebMCPToolDescriptor:
        if not self.name.strip():
            raise ValueError("name must not be empty")
        if not self.description.strip():
            raise ValueError("description must not be empty")
        if not self.origin.strip():
            raise ValueError("origin must not be empty")
        if not isinstance(self.input_schema, dict) or not isinstance(
            self.output_schema, dict
        ):
            raise ValueError("input_schema and output_schema must be objects")
        return self


class PCESelectionPolicy(BaseModel):
    """User-owned constraints applied before a provider action is selected."""

    allowed_origins: list[str] = Field(default_factory=list)
    denied_origins: list[str] = Field(default_factory=list)
    denied_tools: list[str] = Field(default_factory=list)
    denied_effects: list[str] = Field(default_factory=list)
    maximum_risk_class: RiskClass = RiskClass.R1_REVERSIBLE_ADMINISTRATIVE
    require_reversible: bool = False

    model_config = ConfigDict(extra="forbid", frozen=True)


class WebMCPHandshake(BaseModel):
    """The result of matching provider capabilities to PCE policy."""

    tool: WebMCPToolDescriptor
    policy_digest: str
    status: HandshakeStatus
    reasons: list[str] = Field(default_factory=list)

    model_config = ConfigDict(extra="forbid", frozen=True)

    @property
    def accepted(self) -> bool:
        return self.status == HandshakeStatus.ACCEPTED


def select_webmcp_tools(
    tools: list[WebMCPToolDescriptor], policy: PCESelectionPolicy
) -> list[WebMCPToolDescriptor]:
    """Return only capabilities Just Algo may present for selection.

    Filtering happens before execution and before a provider's broader UI
    becomes part of the decision path. This does not execute, authorize, or
    verify a tool call.
    """

    maximum = {
        RiskClass.R0_INFORMATIONAL: 0,
        RiskClass.R1_REVERSIBLE_ADMINISTRATIVE: 1,
        RiskClass.R2_OPERATIONAL: 2,
        RiskClass.R3_FINANCIAL_LEGAL: 3,
        RiskClass.R4_RIGHTS_IMPACTING: 4,
        RiskClass.R5_SAFETY_CRITICAL: 5,
    }[policy.maximum_risk_class]

    selected: list[WebMCPToolDescriptor] = []
    for tool in tools:
        risk = {
            RiskClass.R0_INFORMATIONAL: 0,
            RiskClass.R1_REVERSIBLE_ADMINISTRATIVE: 1,
            RiskClass.R2_OPERATIONAL: 2,
            RiskClass.R3_FINANCIAL_LEGAL: 3,
            RiskClass.R4_RIGHTS_IMPACTING: 4,
            RiskClass.R5_SAFETY_CRITICAL: 5,
        }[tool.risk_class]
        if policy.allowed_origins and tool.origin not in policy.allowed_origins:
            continue
        if tool.origin in policy.denied_origins:
            continue
        if tool.name in policy.denied_tools:
            continue
        if set(tool.effects) & set(policy.denied_effects):
            continue
        if risk > maximum:
            continue
        if policy.require_reversible and not tool.reversible:
            continue
        selected.append(tool)
    return selected


def handshake(
    tool: WebMCPToolDescriptor, policy: PCESelectionPolicy
) -> WebMCPHandshake:
    """Evaluate one provider capability against the user's policy."""

    selected = select_webmcp_tools([tool], policy)
    if selected:
        return WebMCPHandshake(
            tool=tool,
            policy_digest=canonical_digest(policy.model_dump(mode="json")),
            status=HandshakeStatus.ACCEPTED,
            reasons=["capability satisfies PCE selection policy"],
        )

    reasons: list[str] = []
    if policy.allowed_origins and tool.origin not in policy.allowed_origins:
        reasons.append("origin is not allowed")
    if tool.origin in policy.denied_origins:
        reasons.append("origin is denied")
    if tool.name in policy.denied_tools:
        reasons.append("tool is denied")
    if set(tool.effects) & set(policy.denied_effects):
        reasons.append("tool has a denied effect")
    if policy.require_reversible and not tool.reversible:
        reasons.append("tool is not reversible")
    if not reasons:
        reasons.append("tool risk exceeds policy maximum")
    return WebMCPHandshake(
        tool=tool,
        policy_digest=canonical_digest(policy.model_dump(mode="json")),
        status=HandshakeStatus.REJECTED,
        reasons=reasons,
    )
