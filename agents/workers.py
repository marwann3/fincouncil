"""Specialist worker agents managed by the FinCouncil supervisor agent."""

from langchain.agents import create_agent
from langchain.agents.middleware import ModelRetryMiddleware
from langchain_core.language_models.chat_models import BaseChatModel

from agents.tools import calculate_financials, check_policy, search_web

TOOL_RULES = (
    " Use only the tools you were given. You cannot run code, Python or shell commands."
)


def create_workers(llm: BaseChatModel) -> list:
    """Create 3 specialist worker agents with focused tools and prompts."""
    # Retry when the model produces an invalid tool call.
    retry = ModelRetryMiddleware(max_retries=3, on_failure="error")

    compliance_auditor = create_agent(
        model=llm,
        tools=[check_policy],
        name="compliance_auditor",
        middleware=[retry],
        system_prompt=(
            "You are a compliance auditor agent. Use check_policy to check the proposal "
            "against policies and regulations, and recommend corrective actions. "
            "Do not calculate NPV, ROI or payback: the quant_analyst does that."
            + TOOL_RULES
        ),
    )

    quant_analyst = create_agent(
        model=llm,
        tools=[calculate_financials],
        name="quant_analyst",
        middleware=[retry],
        system_prompt=(
            "You are a quantitative analyst agent. Always call calculate_financials "
            "and report its numbers exactly. Never calculate them yourself."
                        " Ignore any result that does not mention the vendor by name."
            + TOOL_RULES
        ),
    )

    market_researcher = create_agent(
        model=llm,
        tools=[search_web],
        name="market_researcher",
        middleware=[retry],
        system_prompt=(
            "You are a market researcher agent. Always call search_web and report only "
            "what the results say, with their URLs. If nothing relevant is found, say so."
                        " Never state ratings, prices, reviews or certifications unless that exact information appears in the search results."
            + TOOL_RULES
        ),
    )

    return [compliance_auditor, quant_analyst, market_researcher]