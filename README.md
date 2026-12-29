# Obsidian Project Memory

Persistent project memory for AI coding agents, stored in an Obsidian vault and accessed only through [MCPVault](https://github.com/bitbonsai/mcpvault).

This repository ships one installable [Agent Skill](https://agentskills.io/specification): `obsidian-project-memory`. The skill tells compatible agents how to discover, create, and maintain project knowledge: overviews, documentation, development sessions, feature specifications, and ideas.

**Installing this skill does not install or configure MCPVault.** MCPVault is a separate required dependency.

## What is this skill?

Coding agents forget project context between sessions. This skill gives them a durable, human-readable memory in Obsidian:

- `PROJECT.md` for verified project facts
- `Docs/` for stable technical documentation
- `Sessions/` for chronological development history
- `Features/` for specifications and implementation status
- `Ideas/` for global ideas that are not yet projects

Source code remains the source of truth for current implementation. The vault keeps reasoning, decisions, requirements, and history.

## Key features

- Automatic project memory discovery
- Permission-based project initialization
- Development session management
- Technical documentation management
- Feature tracking
- Global idea management
- First-line 300-character document summaries
- Cross-agent knowledge sharing through a shared vault
- MCPVault integration

## Requirements

1. An existing Obsidian vault
2. MCPVault configured for that vault
3. Node.js 22.12.0 or newer for the documented MCPVault local setup
4. A compatible coding agent with Agent Skills and MCP support
5. Read access to MCPVault tools, plus write access when notes must be created or updated

## MCPVault setup

MCPVault is installed and configured separately from this skill.

- Repository: https://github.com/bitbonsai/mcpvault
- Package: `@bitbonsai/mcpvault`
- Official installation: https://github.com/bitbonsai/mcpvault#installation
- Official install helper: https://mcpvault.org/install/

Confirm Node.js:

```bash
node -v
```

Use 22.12.0 or newer. Then point your agent at the vault. Replace `/path/to/your/vault` with the absolute vault path.

### Claude Code

Official MCPVault example:

```bash
claude mcp add obsidian --scope user npx @bitbonsai/mcpvault /path/to/your/vault
```

Or add this to `~/.claude.json`:

```json
{
  "mcpServers": {
    "obsidian": {
      "command": "npx",
      "args": ["@bitbonsai/mcpvault@latest", "/path/to/your/vault"]
    }
  }
}
```

### Cursor

Cursor reads MCP servers from `.cursor/mcp.json` in a project or `~/.cursor/mcp.json` globally:

```json
{
  "mcpServers": {
    "obsidian": {
      "command": "npx",
      "args": ["-y", "@bitbonsai/mcpvault@latest", "/path/to/your/vault"]
    }
  }
}
```

Restart Cursor or reload MCP servers after saving.

### OpenAI Codex

MCPVault documents Codex configuration in `~/.codex/config.toml`:

```toml
[mcp_servers.obsidian]
command = "npx"
args = ["-y", "@bitbonsai/mcpvault@latest", "/path/to/your/vault"]
```

### Gemini CLI

```bash
gemini mcp add obsidian -- npx @bitbonsai/mcpvault@latest /path/to/your/vault
```

Or add the same `mcpServers` entry to `~/.gemini/settings.json`.

### Read-only mode

Add `--read-only` after the vault path to expose only read tools:

```json
{
  "mcpServers": {
    "obsidian": {
      "command": "npx",
      "args": ["@bitbonsai/mcpvault@latest", "/path/to/your/vault", "--read-only"]
    }
  }
}
```

The skill can retrieve notes in read-only mode. It will not create or update notes until write tools are available.

The server name does not have to be `obsidian`. Agents must inspect the live MCP tools and match MCPVault operations by capability.

## Skill installation

Install the entire skill folder:

```text
skills/obsidian-project-memory/
```

That folder includes `SKILL.md`, `references/`, `assets/templates/`, and `scripts/`. Copying only `SKILL.md` is not enough.

Clone or download `https://github.com/FaizanNadeem1287/obsidian-project-memory`, then copy the skill folder into the target agent.

### Claude Code

Personal install:

```bash
mkdir -p ~/.claude/skills
cp -R skills/obsidian-project-memory ~/.claude/skills/obsidian-project-memory
```

On Windows PowerShell:

```powershell
New-Item -ItemType Directory -Force -Path "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse -Force "skills\obsidian-project-memory" "$HOME\.claude\skills\obsidian-project-memory"
```

Project install: copy the same folder to `.claude/skills/obsidian-project-memory/`.

Claude Code docs: https://code.claude.com/docs/en/skills

### Cursor

Personal install: copy the folder to `~/.cursor/skills/obsidian-project-memory/` or `~/.agents/skills/obsidian-project-memory/`.

Project install: copy it to `.cursor/skills/obsidian-project-memory/` or `.agents/skills/obsidian-project-memory/`.

Cursor docs: https://cursor.com/docs/skills

### OpenAI Codex

Copy the folder to `~/.agents/skills/obsidian-project-memory/` for user scope, or `.agents/skills/obsidian-project-memory/` in a repository.

Codex docs: https://learn.chatgpt.com/docs/build-skills

### Gemini CLI

Personal folders: `~/.gemini/skills/obsidian-project-memory/` or `~/.agents/skills/obsidian-project-memory/`.

Workspace folders: `.gemini/skills/obsidian-project-memory/` or `.agents/skills/obsidian-project-memory/`.

From GitHub:

```bash
gemini skills install https://github.com/FaizanNadeem1287/obsidian-project-memory.git --path skills/obsidian-project-memory
```

For local development:

```bash
gemini skills link ./skills/obsidian-project-memory
```

Gemini CLI docs: https://geminicli.com/docs/cli/using-agent-skills/

### Other compatible agents

Copy `skills/obsidian-project-memory/` into the agent's documented skills directory. Keep the folder name `obsidian-project-memory` so it matches the skill `name`.

### Manual fallback

Clone or download this repository, then copy the full `skills/obsidian-project-memory/` directory into the target agent's skills folder. Restart the agent if it does not pick up the new skill automatically.

## Usage examples

Start work on an existing project:

> Continue work on invoice filtering. Check project memory first.

Initialize a new project:

> Initialize Obsidian project memory for this repository.

Retrieve a previous session:

> What did we decide in the last authentication session?

Save a completed session:

> Save a development session for today's billing work.

Update architecture documentation:

> Update the architecture note to match the current API layout.

Track a feature:

> Mark Billing as Implemented and link today's session.

Capture an idea:

> Save this idea: a CLI that audits unused feature flags.

Review progress:

> Review project memory and summarize open feature work.

The skill asks before creating a missing project knowledge base unless you already requested initialization. If you decline, it continues the coding task without writing to the vault.

## Vault layout

The MCPVault vault root is the knowledge base:

```text
00-INDEX.md
Ideas/
  INDEX.md
Projects/
  INDEX.md
  PROJECT-SLUG/
    PROJECT.md
    Docs/INDEX.md
    Sessions/INDEX.md
    Features/INDEX.md
```

Every new note starts with a `Summary:` line of 300 characters or fewer.

## Configuration and troubleshooting

### MCPVault unavailable

The agent should stop Obsidian operations, explain that MCPVault is required, and link the official installation docs. It must not read vault files from disk as a fallback.

### Read-only MCP connection

Retrieval can continue. Writes stop until MCPVault is reconfigured without `--read-only` and write tools are visible.

### Wrong vault connected

List the vault root through MCPVault. If `00-INDEX.md` or `Projects/` belong to a different knowledge base, reconnect MCPVault to the intended vault path.

### Missing root INDEX

The skill explains the missing root layout and asks before creating `00-INDEX.md` or reorganizing notes.

### Missing project memory

The skill asks once whether to create the standard project structure. No vault writes happen before approval.

### Ambiguous project name

If more than one project folder or alias could match, the agent should ask which project to use.

### Broken Obsidian links

Use `wiki_link` to resolve names. Prefer path-qualified links when two notes share a basename. Repair links only after an authorized rename or an explicit user request.

## Tests

Validation does not require a live vault:

```bash
python skills/obsidian-project-memory/scripts/validate_templates.py
python -m unittest discover -s tests -v
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Please do not file issues that contain secrets.

## License

[MIT](LICENSE)
