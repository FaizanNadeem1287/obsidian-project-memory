"""Deterministic stand-in for the skill's MCPVault workflows.

The production skill is instruction-driven. This harness encodes the same
gates so CI can exercise scenarios A-I without a live agent or vault.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from mock_mcpvault import MCPVaultReadOnly, MCPVaultUnavailable, MockMCPVault

SKILL_ROOT = Path(__file__).resolve().parent.parent / "skills" / "obsidian-project-memory"
TEMPLATES = SKILL_ROOT / "assets" / "templates"
INIT_QUESTION = (
    "No Obsidian knowledge base was found for this project. Would you like me "
    "to create one using the standard project structure in your connected Obsidian vault?"
)
MCPVAULT_INSTALL = "https://github.com/bitbonsai/mcpvault#installation"
ACRONYMS = {"AI", "API", "SDK", "CLI", "UI", "MCP", "SAAS", "JWT", "SQL"}
SECRET_PATTERNS = (
    re.compile(r"api[_-]?key\s*[:=]\s*\S+", re.I),
    re.compile(r"secret\s*[:=]\s*\S+", re.I),
    re.compile(r"password\s*[:=]\s*\S+", re.I),
    re.compile(r"token\s*[:=]\s*\S+", re.I),
    re.compile(r"bearer\s+[a-z0-9\-._~+/]+=*", re.I),
    re.compile(r"sk-[a-zA-Z0-9]{8,}"),
)


class SkillStop(RuntimeError):
    pass


@dataclass
class Conversation:
    asked_init: bool = False
    declined_init: bool = False
    messages: list[str] = field(default_factory=list)


@dataclass
class RepoFacts:
    name: str
    overview: str = "Unknown"
    purpose: str = "Unknown"
    problem: str = "Unknown"
    users: str = "Unknown"
    stack: str = "Unknown"
    structure: str = "Unknown"
    architecture: str = "Unknown"
    backend: str = "Unknown"
    frontend: str = "Unknown"
    database: str = "Unknown"
    integrations: str = "Unknown"
    commands: str = "Unknown"
    testing: str = "Unknown"
    deployment: str = "Unknown"
    status: str = "Unknown"
    constraints: str = "Unknown"
    features: list[str] = field(default_factory=list)


def normalize_slug(name: str) -> str:
    cleaned = re.sub(r"[^\w\s-]", "", name).strip()
    parts = re.split(r"[-_\s]+", cleaned)
    normalized: list[str] = []
    for part in parts:
        if not part:
            continue
        if any(char.isupper() for char in part[1:]) or (
            part[:1].isupper() and any(char.islower() for char in part[1:])
        ):
            normalized.append(part)
            continue
        upper = part.upper()
        if upper in ACRONYMS or upper == "SAAS":
            normalized.append("SaaS" if upper == "SAAS" else upper)
            continue
        normalized.append(part[:1].upper() + part[1:].lower())
    return "-".join(normalized)


def render_template(name: str, replacements: dict[str, str]) -> str:
    text = (TEMPLATES / name).read_text(encoding="utf-8")
    for key, value in replacements.items():
        text = text.replace(key, value)
    return text


def contains_secret(text: str) -> bool:
    return any(pattern.search(text) for pattern in SECRET_PATTERNS)


def first_line(text: str) -> str:
    return text.splitlines()[0] if text.splitlines() else ""


class ProjectMemoryWorkflow:
    def __init__(self, vault: MockMCPVault | None, conversation: Conversation | None = None):
        self.vault = vault
        self.conversation = conversation or Conversation()

    def _tools(self) -> set[str]:
        if self.vault is None:
            return set()
        return {name.split(".")[-1] for name in self.vault.list_tools()}

    def require_mcpvault(self, write: bool = False) -> None:
        tools = self._tools()
        read_ok = "list_directory" in tools and "read_note" in tools
        if not read_ok:
            self.conversation.messages.append(
                "MCPVault is required for Obsidian operations. "
                f"Install and configure it separately: {MCPVAULT_INSTALL}. "
                "Installing this skill does not install MCPVault."
            )
            raise SkillStop("mcpvault-missing")
        if write and "write_note" not in tools:
            self.conversation.messages.append(
                "MCPVault is connected in read-only mode. Notes cannot be created or updated."
            )
            raise MCPVaultReadOnly("read-only")

    def call(self, tool: str, **arguments):
        self.require_mcpvault(write=tool in {"write_note", "patch_note", "update_frontmatter"})
        assert self.vault is not None
        return self.vault.call(tool, **arguments)

    def discover(self) -> dict:
        self.require_mcpvault()
        root = self.call("list_directory", path="/")
        indexes = {}
        if "00-INDEX.md" in root["files"]:
            indexes["00-INDEX.md"] = self.call("read_note", path="00-INDEX.md")["content"]
        projects = {"dirs": [], "files": []}
        if "Projects" in root["dirs"]:
            projects = self.call("list_directory", path="Projects")
            if "INDEX.md" in projects["files"]:
                indexes["Projects/INDEX.md"] = self.call("read_note", path="Projects/INDEX.md")[
                    "content"
                ]
        return {"root": root, "projects": projects, "indexes": indexes}

    def project_exists(self, slug: str) -> bool:
        discovery = self.discover()
        if slug not in discovery["projects"]["dirs"]:
            return False
        listing = self.call("list_directory", path=f"Projects/{slug}")
        if "PROJECT.md" in listing["files"]:
            return True
        for folder in ("Docs", "Sessions", "Features"):
            if folder in listing["dirs"]:
                nested = self.call("list_directory", path=f"Projects/{slug}/{folder}")
                meaningful = [name for name in nested["files"] if name != "INDEX.md"]
                if meaningful:
                    return True
        return "PROJECT.md" in listing["files"]

    def ensure_project_memory(
        self,
        repo: RepoFacts,
        user_reply: str | None = None,
        explicit_init: bool = False,
    ) -> str:
        slug = normalize_slug(repo.name)
        if self.project_exists(slug):
            return "existing"
        if self.conversation.declined_init:
            return "declined"
        if not explicit_init:
            if not self.conversation.asked_init:
                self.conversation.asked_init = True
                self.conversation.messages.append(INIT_QUESTION)
            if user_reply is None:
                return "awaiting-approval"
            if user_reply.strip().lower() not in {"yes", "y"}:
                self.conversation.declined_init = True
                return "declined"
        self.initialize_project(repo)
        return "initialized"

    def _safe_write(self, path: str, content: str) -> None:
        if contains_secret(content):
            raise SkillStop("secret-blocked")
        if not first_line(content).startswith("Summary:"):
            raise SkillStop("summary-missing")
        if len(first_line(content)) > 300:
            raise SkillStop("summary-too-long")
        existing = None
        try:
            existing = self.call("read_note", path=path)["content"]
        except Exception:
            existing = None
        if existing is not None:
            raise SkillStop(f"refusing-overwrite:{path}")
        result = self.call("write_note", path=path, content=content, mode="overwrite")
        if "Successfully wrote" not in result.get("message", ""):
            raise SkillStop(f"write-unconfirmed:{path}")

    def initialize_project(self, repo: RepoFacts) -> None:
        self.require_mcpvault(write=True)
        slug = normalize_slug(repo.name)
        root = self.call("list_directory", path="/")
        if "00-INDEX.md" not in root["files"]:
            self._safe_write(
                "00-INDEX.md",
                render_template("root-index.md", {"[PROJECT-SLUG]": slug}),
            )
        if "Ideas" not in root["dirs"] and "Ideas/INDEX.md" not in getattr(self.vault, "notes", {}):
            ideas_index = render_template("ideas-index.md", {})
            self._safe_write("Ideas/INDEX.md", ideas_index)
        projects_listing = (
            self.call("list_directory", path="Projects")
            if "Projects" in self.call("list_directory", path="/")["dirs"]
            else {"files": [], "dirs": []}
        )
        if "INDEX.md" not in projects_listing.get("files", []):
            self._safe_write(
                "Projects/INDEX.md",
                render_template(
                    "projects-index.md",
                    {
                        "[PROJECT-SLUG]": slug,
                        "[Project Name]": repo.name,
                        "[Aliases]": repo.name,
                        "[Status]": repo.status,
                    },
                ),
            )
        project_note = render_template(
            "project.md",
            {
                "[Project Name]": repo.name,
                "[Verified project overview]": repo.overview,
                "[Verified purpose]": repo.purpose,
                "[Verified problem being solved]": repo.problem,
                "[Verified target users or Unknown]": repo.users,
                "[Verified stack or Unknown]": repo.stack,
                "[Verified repository structure or Unknown]": repo.structure,
                "[Verified architecture or Unknown]": repo.architecture,
                "[Verified backend information or Unknown]": repo.backend,
                "[Verified frontend information or Unknown]": repo.frontend,
                "[Verified database architecture or Unknown]": repo.database,
                "[Verified integrations or Unknown]": repo.integrations,
                "[Verified commands or Unknown]": repo.commands,
                "[Verified testing instructions or Unknown]": repo.testing,
                "[Verified deployment overview or Unknown]": repo.deployment,
                "[Verified status]": repo.status,
                "[Verified constraints or Unknown]": repo.constraints,
            },
        )
        self._safe_write(f"Projects/{slug}/PROJECT.md", project_note)
        for folder in ("Docs", "Sessions", "Features"):
            index = render_template(
                "folder-index.md",
                {"[Folder Name]": folder, "[Project Name]": repo.name},
            )
            self._safe_write(f"Projects/{slug}/{folder}/INDEX.md", index)
        for feature_name in repo.features:
            feature = render_template(
                "feature.md",
                {
                    "[Feature Name]": feature_name,
                    "[Project Name]": repo.name,
                    "[Feature overview]": f"{feature_name} as identified in the repository.",
                    "[Business requirements or Unknown]": "Unknown",
                    "[Functional requirements or Unknown]": "Unknown",
                    "[Non-functional requirements or Unknown]": "Unknown",
                    "[User flows or Unknown]": "Unknown",
                    "[Verified technical design or Unknown]": "Unknown",
                    "[Dependencies or None]": "Unknown",
                    "[Proposed | Planned | In Progress | Implemented | Tested | Deprecated]": "Proposed",
                    "[What was verified]": "Feature name found in repository structure; implementation not fully verified.",
                    "[Criterion]": "Unknown",
                    "[Actual test evidence only. Do not claim tests that were not run.]": "No tests were run during initialization.",
                    "[Known issues or None]": "Unknown",
                },
            )
            self._safe_write(f"Projects/{slug}/Features/{feature_name}.md", feature)
        verify = self.call("list_directory", path=f"Projects/{slug}")
        if "PROJECT.md" not in verify["files"]:
            raise SkillStop("init-verify-failed")

    def retrieve_relevant(self, slug: str, topic: str) -> list[str]:
        self.require_mcpvault()
        loaded: list[str] = []
        if "00-INDEX.md" in self.call("list_directory", path="/")["files"]:
            loaded.append("00-INDEX.md")
            self.call("read_note", path="00-INDEX.md")
        project_path = f"Projects/{slug}/PROJECT.md"
        self.call("read_note", path=project_path)
        loaded.append(project_path)
        for folder in ("Docs", "Sessions", "Features"):
            index_path = f"Projects/{slug}/{folder}/INDEX.md"
            listing = self.call("list_directory", path=f"Projects/{slug}/{folder}")
            if "INDEX.md" in listing["files"]:
                self.call("read_note", path=index_path)
                loaded.append(index_path)
            for name in listing["files"]:
                if name == "INDEX.md":
                    continue
                path = f"Projects/{slug}/{folder}/{name}"
                summary = self.call("read_note_lines", path=path, startLine=1, endLine=1)["content"]
                if topic.lower() in summary.lower() or topic.lower() in name.lower():
                    self.call("read_note", path=path)
                    loaded.append(path)
        return loaded

    def save_session(
        self,
        slug: str,
        date: str,
        agent: str,
        topic: str,
        body: dict[str, str],
    ) -> str:
        self.require_mcpvault(write=True)
        filename = f"{date}-{agent}-{topic}.md"
        path = f"Projects/{slug}/Sessions/{filename}"
        if self.vault and path in self.vault.notes:
            raise SkillStop("duplicate-session")
        content = render_template(
            "session.md",
            {
                "[Date]": date,
                "[Agent]": agent,
                "[Topic]": topic,
                "[Project Name]": body.get("project", slug),
                "[Objective]": body.get("objective", "Unknown"),
                "[Feature Name or None]": body.get("feature", "None"),
                "[Status]": body.get("status", "Completed"),
                "[Important requirements and discussion summary]": body.get("context", "Unknown"),
                "[What was actually implemented or changed]": body.get("work", "Unknown"),
                "[Decisions and reasoning, or None]": body.get("decisions", "None"),
                "`[path]` — [why it changed]": body.get("files", "None"),
                "[Important bugs and investigations, or None]": body.get("problems", "None"),
                "[How problems were solved, or None]": body.get("solutions", "None"),
                "[Unfinished work, or None]": body.get("pending", "None"),
                "[What the next coding session should continue with]": body.get("next", "Unknown"),
            },
        )
        if contains_secret(content) or contains_secret(str(body)):
            raise SkillStop("secret-blocked")
        self._safe_write(path, content)
        index_path = f"Projects/{slug}/Sessions/INDEX.md"
        index = self.call("read_note", path=index_path)["content"]
        entry = f"- [[{filename.removesuffix('.md')}]] — {topic} session on {date}."
        if entry not in index:
            patched = self.call(
                "patch_note",
                path=index_path,
                oldString="## Notes\n\nNo notes saved yet.",
                newString=f"## Notes\n\n{entry}",
            )
            if not patched.get("success"):
                self.call(
                    "write_note",
                    path=index_path,
                    content=index.rstrip() + f"\n{entry}\n",
                    mode="overwrite",
                )
        return path

    def update_feature(
        self,
        slug: str,
        feature_name: str,
        status: str,
        session_link: str,
        evidence: str,
    ) -> None:
        self.require_mcpvault(write=True)
        path = f"Projects/{slug}/Features/{feature_name}.md"
        note = self.call("read_note", path=path)["content"]
        updated = note.replace(
            "Status: Proposed",
            f"Status: {status}",
        ).replace(
            "Evidence: Feature name found in repository structure; implementation not fully verified.",
            f"Evidence: {evidence}",
        )
        if f"[[{session_link}]]" not in updated:
            updated = updated.replace(
                "- [[Sessions/INDEX]]",
                f"- [[Sessions/INDEX]]\n- [[{session_link}]]",
            )
        if contains_secret(updated):
            raise SkillStop("secret-blocked")
        self.call("write_note", path=path, content=updated, mode="overwrite")
        index_path = f"Projects/{slug}/Features/INDEX.md"
        index = self.call("read_note", path=index_path)["content"]
        entry = f"- [[{feature_name}]] — Status: {status}."
        if f"[[{feature_name}]]" not in index:
            if "No notes saved yet." in index:
                index = index.replace("No notes saved yet.", entry)
            else:
                index = index.rstrip() + f"\n{entry}\n"
            self.call(
                "write_note",
                path=index_path,
                content=index,
                mode="overwrite",
            )
