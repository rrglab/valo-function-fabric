from __future__ import annotations

import pytest

from valo_function_fabric.contracts import (
    HandshakeStatus,
    PCESelectionPolicy,
    RiskClass,
    WebMCPToolDescriptor,
    handshake,
    select_webmcp_tools,
)


def _tool(
    name: str = "add_to_cart",
    *,
    effects: list[str] | None = None,
    reversible: bool = True,
    risk_class: RiskClass = RiskClass.R1_REVERSIBLE_ADMINISTRATIVE,
) -> WebMCPToolDescriptor:
    return WebMCPToolDescriptor(
        name=name,
        description="Add the selected item to the cart",
        origin="https://shop.example",
        input_schema={"type": "object"},
        output_schema={"type": "object"},
        effects=effects or ["CART_MUTATION"],
        reversible=reversible,
        risk_class=risk_class,
    )


def test_pce_filters_denied_capabilities_before_selection() -> None:
    tools = [
        _tool(),
        _tool(
            "subscribe",
            effects=["RECURRING_CHARGE"],
            reversible=False,
            risk_class=RiskClass.R3_FINANCIAL_LEGAL,
        ),
    ]
    policy = PCESelectionPolicy(denied_effects=["RECURRING_CHARGE"])
    assert [tool.name for tool in select_webmcp_tools(tools, policy)] == ["add_to_cart"]


def test_handshake_rejects_denied_tool_with_reason() -> None:
    result = handshake(
        _tool("upsell"),
        PCESelectionPolicy(denied_tools=["upsell"]),
    )
    assert result.status == HandshakeStatus.REJECTED
    assert result.accepted is False
    assert "tool is denied" in result.reasons


def test_handshake_accepts_reversible_low_risk_tool() -> None:
    result = handshake(
        _tool(),
        PCESelectionPolicy(require_reversible=True),
    )
    assert result.status == HandshakeStatus.ACCEPTED
    assert result.policy_digest


def test_policy_does_not_authorize_execution() -> None:
    tool = _tool()
    policy = PCESelectionPolicy()
    result = handshake(tool, policy)
    assert result.accepted is True
    assert not hasattr(result, "execute")


def test_descriptor_requires_description() -> None:
    with pytest.raises(ValueError):
        WebMCPToolDescriptor(
            name="x",
            description="",
            origin="https://shop.example",
        )
