"""Language-model clients: claude -p (the default), the Anthropic API, and a scripted test double."""

from seeker.models.anthropic_model import AnthropicModel
from seeker.models.base import LanguageModel, ModelCallFailed, ModelReply, ModelRequest, OutputSpec, RetryContext, SearchResult
from seeker.models.claude_cli import ApiKeyInUse, ClaudeCli, ClaudeCliModel
from seeker.models.scripted import ScriptedModel, ScriptExhausted

__all__ = [
    "AnthropicModel",
    "ApiKeyInUse",
    "ClaudeCli",
    "ClaudeCliModel",
    "LanguageModel",
    "ModelCallFailed",
    "ModelReply",
    "ModelRequest",
    "OutputSpec",
    "RetryContext",
    "ScriptExhausted",
    "ScriptedModel",
    "SearchResult",
]
