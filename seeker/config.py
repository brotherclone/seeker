"""Local configuration: where things live, what models cost, and how models are called.

Everything location-dependent comes from ``seeker.yaml`` so a run can move
(local Mac today, the cloud later) by changing config, not code. Models are
called through ``claude -p`` on the Claude subscription by default
(``model_backend: claude-cli``). The API is used only when ``seeker.yaml`` says
``model_backend: api``; an API key in the environment never chooses it. The API
key is never read from ``seeker.yaml``: it comes from ``ANTHROPIC_API_KEY``, the
Keychain or a git-ignored ``.env`` beside it.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from datetime import date
from enum import StrEnum
from pathlib import Path
from typing import ClassVar

import yaml
from pydantic import ConfigDict, Field, SecretStr, ValidationError, field_validator

from seeker.models import AnthropicModel, ClaudeCli, ClaudeCliModel, LanguageModel
from seeker.ontology import Generation, ModelId, SeekerModel, Usage

CONFIG_NAME = "seeker.yaml"
CONFIG_ENV = "SEEKER_CONFIG"
KEY_ENV = "ANTHROPIC_API_KEY"
VAULT_ENV = "SEEKER_VAULT"
WORKSPACE_ENV = "SEEKER_SCHEDULE_WORKSPACE"
PER_MILLION = 1_000_000
FORBIDDEN_KEYS = ("api_key", "anthropic_api_key")
KEYCHAIN_SERVICE = "seeker"
KEYCHAIN_ACCOUNT = "anthropic"
CLAUDE_BIN_ENV = "CLAUDE_BIN"
OAUTH_TOKEN_ENV = "CLAUDE_CODE_OAUTH_TOKEN"
CLAUDE_FALLBACKS = (
    Path("~/.local/bin/claude"),
    Path("~/.claude/local/claude"),
    Path("/opt/homebrew/bin/claude"),
    Path("/usr/local/bin/claude"),
)


class ConfigError(Exception):
    """seeker.yaml is missing, malformed, or asks for something it must not hold."""


class MissingApiKey(ConfigError):
    def __init__(self, env_file: Path) -> None:
        super().__init__(
            f"no API key: set {KEY_ENV} in the environment, store it in the macOS Keychain "
            f"(security add-generic-password -s {KEYCHAIN_SERVICE} -a {KEYCHAIN_ACCOUNT} -w), "
            f"or add {KEY_ENV}=... to {env_file} (git-ignored)"
        )


class ClaudeNotFound(ConfigError):
    def __init__(self, env_file: Path) -> None:
        super().__init__(
            f"the claude CLI was not found: install Claude Code, or set {CLAUDE_BIN_ENV}=/path/to/claude in "
            f"{env_file} (git-ignored) or claude_cli.binary in seeker.yaml"
        )


class ClaudeNotExecutable(ConfigError):
    def __init__(self, path: Path) -> None:
        super().__init__(f"the claude CLI at {path} is not executable: fix its permissions or point {CLAUDE_BIN_ENV} at another")


class VaultNotConfigured(ConfigError):
    def __init__(self, env_file: Path) -> None:
        super().__init__(
            f"no Obsidian vault configured: add {VAULT_ENV}=/path/to/vault to {env_file} "
            f"(git-ignored), or set {VAULT_ENV} in the environment"
        )


class UnpricedModelError(ConfigError):
    def __init__(self, model: str) -> None:
        self.model = model
        super().__init__(f"model {model} has no entry in the price table (seeker.yaml: prices.models)")


class VaultFolders(SeekerModel):
    """Where Seeker keeps its notes inside the vault, relative to the vault root.
    A shared convention, so it lives in the committed seeker.yaml."""

    model_config = ConfigDict(title="VaultFolders")

    works: Path = Field(default=Path("Works"), description="One note per captured work.")
    cards: Path = Field(default=Path("Cards"), description="One synced note per deck card.")
    runs: Path = Field(default=Path("Runs"), description="One note per scheduled trigger that did work.")

    @field_validator("works", "cards", "runs")
    @classmethod
    def _relative(cls, folder: Path) -> Path:
        if folder.is_absolute() or ".." in folder.parts:
            raise ValueError(f"{folder} must be a folder inside the vault, relative to its root")
        return folder


class VaultLayout(SeekerModel):
    """The resolved vault: its root and the absolute works, cards and runs folders."""

    model_config = ConfigDict(title="VaultLayout")

    root: Path = Field(description="The Obsidian vault root.")
    works: Path = Field(description="Absolute works folder.")
    cards: Path = Field(description="Absolute cards folder.")
    runs: Path = Field(description="Absolute folder for scheduled-run notes.")

    @classmethod
    def under(cls, root: Path, folders: VaultFolders) -> VaultLayout:
        return cls(root=root, works=root / folders.works, cards=root / folders.cards, runs=root / folders.runs)


class PathsConfig(SeekerModel):
    """Where Seeker's files live, resolved to absolute paths."""

    model_config = ConfigDict(title="PathsConfig")

    decks: Path = Field(description="Deck directory.")
    batches: Path = Field(description="Committed draw-batch records.")
    generations: Path = Field(description="Committed generation records.")
    prompts: Path = Field(description="Role files.")
    debates: Path = Field(default=Path("debates"), description="Committed debate-run records.")
    reports: Path = Field(default=Path("reports"), description="Rendered survivor reports.")
    runs: Path = Field(default=Path("runs"), description="Scheduled-run records, one per trigger (git-ignored).")
    reviews: Path = Field(default=Path("reviews"), description="Committed review sign-offs.")
    logs: Path = Field(default=Path("logs"), description="The scheduled job's stdout and stderr (git-ignored).")
    views: Path = Field(
        default=Path("views"), description="The round viewer's JSON export, derived from the records (git-ignored)."
    )
    vault: Path | None = Field(
        default=None, description=f"Obsidian vault root; a fallback for {VAULT_ENV}, which wins."
    )

    def resolved(self, root: Path) -> PathsConfig:
        def place(path: Path) -> Path:
            expanded = path.expanduser()
            return expanded if expanded.is_absolute() else (root / expanded).resolve()

        return PathsConfig(
            decks=place(self.decks),
            batches=place(self.batches),
            generations=place(self.generations),
            prompts=place(self.prompts),
            debates=place(self.debates),
            reports=place(self.reports),
            runs=place(self.runs),
            reviews=place(self.reviews),
            logs=place(self.logs),
            views=place(self.views),
            vault=place(self.vault) if self.vault is not None else None,
        )


class ModelPrice(SeekerModel):
    """List prices for one model, in US dollars per million tokens."""

    model_config = ConfigDict(title="ModelPrice")

    model: ModelId = Field(description="The model these prices apply to.")
    input: float = Field(ge=0, description="Uncached input tokens.")
    output: float = Field(ge=0, description="Output tokens.")
    cache_read: float = Field(ge=0, description="Input tokens read from the prompt cache.")
    cache_write: float = Field(ge=0, description="Input tokens written to the prompt cache.")

    def cost(self, usage: Usage) -> float:
        """Estimated US dollars for ``usage`` at these prices."""
        return (
            usage.input_tokens * self.input
            + usage.output_tokens * self.output
            + usage.cache_read_tokens * self.cache_read
            + usage.cache_write_tokens * self.cache_write
        ) / PER_MILLION


class PriceTable(SeekerModel):
    """Model prices as data, dated so stale prices are visible."""

    model_config = ConfigDict(title="PriceTable")

    as_of: date = Field(description="When these prices were last checked.")
    models: tuple[ModelPrice, ...] = Field(min_length=1, description="One entry per priced model.")
    web_search_per_request: float | None = Field(
        default=None,
        ge=0,
        description="US dollars per server-side web search. Unset means searches cannot be priced.",
    )

    def price_for(self, model: str) -> ModelPrice | None:
        return next((price for price in self.models if price.model == model), None)

    def cost(self, model: str, usage: Usage) -> float:
        """Estimated US dollars for ``usage`` on ``model``: its tokens at that model's rates,
        plus its web searches at the per-search rate."""
        price = self.price_for(model)
        if price is None:
            raise UnpricedModelError(model)
        searches = 0.0
        if usage.web_search_requests:
            if self.web_search_per_request is None:
                raise ConfigError(
                    f"usage has {usage.web_search_requests} web searches but prices.web_search_per_request is not set"
                )
            searches = usage.web_search_requests * self.web_search_per_request
        return price.cost(usage) + searches

    def generation_cost(self, generation: Generation) -> float:
        """A generation's estimated US dollars: its machine checks at the machinist's model, and the
        rest of its usage at the drafting role's model."""
        checks = generation.charged_checks
        drafting = generation.usage - Usage.total(tuple(check.usage for check in checks))
        return round(self.cost(generation.model, drafting) + sum(self.cost(c.model, c.usage) for c in checks), 6)


class TournamentConfig(SeekerModel):
    """Settings for ranking debated ideas."""

    model_config = ConfigDict(title="TournamentConfig")

    max_comparisons: int = Field(
        default=132,
        ge=1,
        description=(
            "The most judge calls one tournament schedules. With both_orders, 132 is round robin for "
            "12 entrants, each pair judged twice."
        ),
    )
    both_orders: bool = Field(
        default=True,
        description="Judge every pair twice, as A/B and then as B/A, so position bias cancels out.",
    )
    max_survivors_per_family: int | None = Field(
        default=1,
        ge=1,
        description=(
            "The most survivors one family (the descendants of one founder) may hold; null means no "
            "cap. Empty slots go to the best remaining entrants by promise."
        ),
    )


class MutationConfig(SeekerModel):
    """Settings for breeding a new round from a debate run's survivors."""

    model_config = ConfigDict(title="MutationConfig")

    reworkings: int = Field(
        default=2,
        ge=1,
        description="Children per survivor that keep its cards and rework the idea after its debate.",
    )
    fresh_ideas: int = Field(
        default=2,
        ge=0,
        description=(
            "Ideas written by the generator from new draws, sharing no card with the rest of the "
            "generation, added after the carried parents. Each founds a family."
        ),
    )


class ScheduleConfig(SeekerModel):
    """When the scheduled run advances a lineage, and when it waits for review."""

    model_config = ConfigDict(title="ScheduleConfig")

    cadence_days: int = Field(
        default=2,
        ge=1,
        description="Days between rounds. A trigger runs once the last round advanced this long ago, less 12 hours.",
    )
    review_every: int = Field(
        default=3,
        ge=1,
        description="The lineage pauses for a sign-off whenever the head's round is a multiple of this.",
    )
    hour: int = Field(default=2, ge=0, le=23, description="Local hour the LaunchAgent fires each day.")
    workspace: Path | None = Field(
        default=None,
        description=(
            "The git worktree the scheduled job runs in, where nobody switches branches. Relative to "
            "seeker.yaml's folder; SEEKER_SCHEDULE_WORKSPACE in the environment or .env wins. Unset "
            "runs the job from the repository root."
        ),
    )


class ModelBackend(StrEnum):
    """How Seeker calls Claude."""

    CLAUDE_CLI = "claude-cli"
    API = "api"


class ClaudeCliConfig(SeekerModel):
    """How the ``claude -p`` backend finds and runs the Claude Code CLI."""

    model_config = ConfigDict(title="ClaudeCliConfig")

    binary: Path | None = Field(
        default=None,
        description=(
            f"The claude executable. {CLAUDE_BIN_ENV} in the environment or .env wins; unset looks on PATH, "
            "then in the usual install folders."
        ),
    )
    timeout_seconds: int = Field(default=1800, ge=30, description="A call still running after this is stopped.")


class SeekerConfig(SeekerModel):
    """The parsed seeker.yaml, with paths resolved against the file's folder."""

    model_config = ConfigDict(title="SeekerConfig")

    SECTIONS: ClassVar[tuple[str, ...]] = (
        "paths", "prices", "vault_folders", "budget_usd", "tournament", "mutation", "schedule",
        "model_backend", "claude_cli",
    )

    root: Path = Field(description="Folder holding seeker.yaml; relative paths resolve against it.")
    paths: PathsConfig
    prices: PriceTable
    vault_folders: VaultFolders = Field(default_factory=VaultFolders)
    budget_usd: float = Field(
        default=5.00, gt=0, description="Estimated spend at which a run stops cleanly, in US dollars."
    )
    tournament: TournamentConfig = Field(default_factory=TournamentConfig)
    mutation: MutationConfig = Field(default_factory=MutationConfig)
    schedule: ScheduleConfig = Field(default_factory=ScheduleConfig)
    model_backend: ModelBackend = Field(
        default=ModelBackend.CLAUDE_CLI,
        description=(
            "claude-cli runs every call through `claude -p` on the Claude subscription; api bills "
            "ANTHROPIC_API_KEY. Only this setting chooses the API, never the key's presence."
        ),
    )
    claude_cli: ClaudeCliConfig = Field(default_factory=ClaudeCliConfig)

    @classmethod
    def find(cls, start: Path | None = None) -> Path:
        """seeker.yaml from $SEEKER_CONFIG, else the nearest one walking up from ``start``."""
        override = os.environ.get(CONFIG_ENV)
        if override:
            path = Path(override).expanduser()
            if not path.is_file():
                raise ConfigError(f"{CONFIG_ENV} points at {path}, which does not exist")
            return path.resolve()
        here = (start or Path.cwd()).resolve()
        for folder in (here, *here.parents):
            candidate = folder / CONFIG_NAME
            if candidate.is_file():
                return candidate
        raise ConfigError(f"no {CONFIG_NAME} found in {here} or any parent folder")

    @classmethod
    def load(cls, path: Path | None = None) -> SeekerConfig:
        source = path.resolve() if path is not None else cls.find()
        try:
            text = source.read_text(encoding="utf-8")
        except FileNotFoundError as exc:
            raise ConfigError(f"{source}: no such config file") from exc
        except OSError as exc:
            raise ConfigError(f"{source}: cannot read config ({exc.strerror or exc})") from exc
        except UnicodeDecodeError as exc:
            raise ConfigError(f"{source}: not UTF-8 text ({exc.reason})") from exc
        try:
            raw = yaml.safe_load(text)
        except yaml.YAMLError as exc:
            raise ConfigError(f"{source}: invalid YAML: {' '.join(str(exc).split())}") from exc
        if not isinstance(raw, dict):
            raise ConfigError(f"{source}: expected a mapping with {', '.join(cls.SECTIONS)}")
        leaked = [key for key in raw if str(key).lower() in FORBIDDEN_KEYS]
        if leaked:
            raise ConfigError(
                f"{source}: '{leaked[0]}' does not belong in {CONFIG_NAME}; API keys go in the "
                f"{KEY_ENV} environment variable or a git-ignored .env file"
            )
        try:
            parsed = cls.model_validate({**raw, "root": source.parent})
        except ValidationError as exc:
            raise ConfigError(f"{source}: {exc}") from exc
        return parsed.model_copy(update={"paths": parsed.paths.resolved(parsed.root)})

    @property
    def env_file(self) -> Path:
        return self.root / ".env"

    def api_key(self) -> SecretStr:
        """The API key from the environment, else the macOS Keychain, else .env; raises MissingApiKey.
        Read only by the api backend."""
        value = os.environ.get(KEY_ENV) or Keychain().get() or DotEnv(self.env_file).get(KEY_ENV)
        if not value:
            raise MissingApiKey(self.env_file)
        return SecretStr(value)


    def claude_binary(self) -> Path:
        """The claude executable from $CLAUDE_BIN, else CLAUDE_BIN in .env, else claude_cli.binary,
        else PATH, else the usual install folders. Raises ClaudeNotFound, or ClaudeNotExecutable for a
        named file that can't be run."""
        named = os.environ.get(CLAUDE_BIN_ENV) or DotEnv(self.env_file).get(CLAUDE_BIN_ENV)
        if named:
            path = Path(named).expanduser()
        elif self.claude_cli.binary is not None:
            path = self.claude_cli.binary.expanduser()
        else:
            found = shutil.which("claude")
            candidates = (Path(found),) if found else ()
            candidates += tuple(fallback.expanduser() for fallback in CLAUDE_FALLBACKS)
            path = next((candidate for candidate in candidates if self._runnable(candidate)), Path("claude"))
        path = path if path.is_absolute() else (self.root / path).resolve()
        if not path.is_file():
            raise ClaudeNotFound(self.env_file)
        if not self._runnable(path):
            raise ClaudeNotExecutable(path)
        return path

    @staticmethod
    def _runnable(path: Path) -> bool:
        return path.is_file() and os.access(path, os.X_OK)

    def language_model(self) -> LanguageModel:
        """The model every role calls: ``claude -p`` on the subscription unless model_backend is api.
        Raises ClaudeNotFound, or MissingApiKey for the api backend, before any call is made."""
        if self.model_backend is ModelBackend.API:
            return AnthropicModel(api_key=self.api_key())
        token = DotEnv(self.env_file).get(OAUTH_TOKEN_ENV)
        return ClaudeCliModel(ClaudeCli(self.claude_binary(), self.claude_cli.timeout_seconds, oauth_token=token))

    def schedule_workspace(self) -> Path | None:
        """The schedule workspace from $SEEKER_SCHEDULE_WORKSPACE, else the same key in .env, else
        schedule.workspace; ``~`` is expanded and a relative path resolves against this config's
        folder. None when none is set."""
        value = os.environ.get(WORKSPACE_ENV) or DotEnv(self.env_file).get(WORKSPACE_ENV)
        path = Path(value) if value else self.schedule.workspace
        if path is None:
            return None
        path = path.expanduser()
        return (path if path.is_absolute() else self.root / path).resolve()

    def vault(self) -> VaultLayout:
        """The vault from $SEEKER_VAULT, else SEEKER_VAULT in .env, else paths.vault.
        Raises VaultNotConfigured when none is set."""
        value = os.environ.get(VAULT_ENV) or DotEnv(self.env_file).get(VAULT_ENV)
        if value:
            root = Path(value).expanduser()
            root = root if root.is_absolute() else (self.root / root).resolve()
        elif self.paths.vault is not None:
            root = self.paths.vault
        else:
            raise VaultNotConfigured(self.env_file)
        return VaultLayout.under(root, self.vault_folders)


class Keychain:
    """A generic password in the macOS login keychain, read with ``security``.

    Any failure (not macOS, no such item, a locked keychain, a timeout) reads as no value,
    so the next key source is tried."""

    TIMEOUT_SECONDS = 5

    def __init__(self, service: str = KEYCHAIN_SERVICE, account: str = KEYCHAIN_ACCOUNT) -> None:
        self.service = service
        self.account = account

    def get(self) -> str | None:
        if sys.platform != "darwin":
            return None
        try:
            found = subprocess.run(
                ["security", "find-generic-password", "-s", self.service, "-a", self.account, "-w"],
                capture_output=True,
                text=True,
                timeout=self.TIMEOUT_SECONDS,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            return None
        value = found.stdout.strip()
        return value if found.returncode == 0 and value else None


class DotEnv:
    """A minimal KEY=value .env reader (comments, blank lines, optional quotes, `export`)."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def get(self, key: str) -> str | None:
        if not self.path.is_file():
            return None
        for line in self.path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            name, _, value = line.removeprefix("export ").partition("=")
            if name.strip() == key:
                return value.strip().strip("'\"")
        return None
