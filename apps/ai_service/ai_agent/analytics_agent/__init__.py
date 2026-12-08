"""Analytics AI Agent: safe structured multi-case NLQ planning and summarization."""

from .agent import plan_nlq_query, summarize_nlq_results
from .prompt import ANALYTICS_PLAN_PROMPT, ANALYTICS_SUMMARIZE_PROMPT
from .schema import ALLOWED_AGGREGATES, ALLOWED_OPERATORS, ALLOWED_SCHEMAS, validate_and_sanitize_plan

__all__ = [
    "ALLOWED_AGGREGATES",
    "ALLOWED_OPERATORS",
    "ALLOWED_SCHEMAS",
    "ANALYTICS_PLAN_PROMPT",
    "ANALYTICS_SUMMARIZE_PROMPT",
    "plan_nlq_query",
    "summarize_nlq_results",
    "validate_and_sanitize_plan",
]
