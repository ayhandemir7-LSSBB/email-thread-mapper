"""Classify analysis failures without copying provider data into logs."""

import openai
from pydantic import ValidationError

from .passages import AssignmentError, CitationError, CoverageError, MissingOutputError

# Only the values in this table and the literals below may enter the log.
# A specific limit takes precedence over a broad insufficient_quota type.
_CODES = {
    "invalid_api_key": "key_rejected",
    "ip_not_authorized": "ip_restricted",
    "unsupported_country_region_territory": "region_restricted",
    "insufficient_permissions": "permission_denied",
    "model_not_found": "model_unavailable",
    "credit_balance_exhausted": "credits_exhausted",
    "organization_spend_limit_exceeded": "organization_spend_limit",
    "project_spend_limit_exceeded": "project_spend_limit",
    "api_key_spend_limit_exceeded": "key_spend_limit",
    "organization_usage_limit_exceeded": "organization_usage_limit",
    "billing_hard_limit_reached": "billing_limit",
    "insufficient_quota": "quota",
    "rate_limit_exceeded": "rate_limit",
    "rate_limit_error": "rate_limit",
    "slow_down": "rate_limit",
    "context_length_exceeded": "input_too_long",
    "invalid_json_schema": "schema_rejected",
    "unsupported_parameter": "unsupported_parameter",
    "invalid_prompt": "prompt_rejected",
}

_STATUS = {
    400: "request_rejected",
    401: "authentication",
    403: "permission_denied",
    404: "resource_unavailable",
    408: "timeout",
    422: "request_rejected",
    429: "limit_unspecified",
}


def failure_category(error: Exception) -> str:
    """Return a fixed label only. Never log the exception, body, IDs or headers."""
    if isinstance(error, openai.APIStatusError):
        for field in (error.code, error.type):
            if isinstance(field, str) and field in _CODES:
                return _CODES[field]
        if error.status_code in (400, 422):
            if error.param == "model":
                return "model_rejected"
            if isinstance(error.param, str) and error.param.startswith("text.format"):
                return "schema_rejected"
        if error.status_code >= 500:
            return "provider_server"
        return _STATUS.get(error.status_code, "provider_response")
    if isinstance(error, openai.APITimeoutError):
        return "timeout"
    if isinstance(error, openai.APIConnectionError):
        return "connection"
    if isinstance(error, openai.APIResponseValidationError):
        return "response_format"
    if isinstance(error, openai.OpenAIError):
        return "provider_client"
    if isinstance(error, CitationError):
        return "source_mismatch"
    if isinstance(error, AssignmentError):
        return "unknown_topic"
    if isinstance(error, CoverageError):
        return "timeline_coverage"
    if isinstance(error, MissingOutputError):
        return "missing_output"
    if isinstance(error, ValidationError):
        return "response_format"
    if isinstance(error, (ValueError, KeyError)):
        return "response_validation"
    if isinstance(error, ImportError):
        return "client_dependency"
    return "unexpected"
