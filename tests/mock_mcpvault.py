"""In-memory MCPVault stand-in for skill workflow tests.

This mock never touches a real Obsidian vault. Tests use it to prove that
skill workflows talk to MCPVault operations instead of the filesystem.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

READ_TOOLS = {
    "read_note",
    "list_directory",
    "read_multiple_notes",
    "search_notes",
    "get_note_outline",
    "read_note_lines",
    "get_frontmatter",
    "get_notes_info",
    "get_vault_stats",
    "wiki_link",
    "list_all_tags",
}

WRITE_TOOLS = {
    "write_note",
    "patch_note",
    "update_frontmatter",
    "manage_tags",
    "move_note",
    "move_file",
    "delete_note",
}


class MCPVaultError(RuntimeError):
    pass


class MCPVaultUnavailable(MCPVaultError):
    pass


class MCPVaultReadOnly(MCPVaultError):
    pass


@dataclass
class MockMCPVault:
    notes: dict[str, str] = field(default_factory=dict)
    available_tools: set[str] = field(default_factory=lambda: set(READ_TOOLS | WRITE_TOOLS))
    read_only: bool = False
    server_name: str = "vault-bridge"
    calls: list[tuple[str, dict[str, Any]]] = field(default_factory=list)
    filesystem_attempts: int = 0

    def list_tools(self) -> list[str]:
        tools = set(self.available_tools)
        if self.read_only:
            tools -= WRITE_TOOLS
        prefix = f"{self.server_name}."
        return sorted(prefix + name for name in tools)

    def _canonical(self, tool_name: str) -> str:
        return tool_name.split(".")[-1]

    def _require(self, tool_name: str) -> str:
        canonical = self._canonical(tool_name)
        available = {self._canonical(name) for name in self.list_tools()}
        if canonical not in available:
            if canonical in WRITE_TOOLS and (self.read_only or canonical not in self.available_tools):
                raise MCPVaultReadOnly(f"{canonical} is unavailable in read-only mode")
            raise MCPVaultUnavailable(f"MCPVault tool unavailable: {canonical}")
        return canonical

    def call(self, tool_name: str, **arguments: Any) -> Any:
        canonical = self._require(tool_name)
        self.calls.append((canonical, arguments))
        handler = getattr(self, canonical)
        return handler(**arguments)

    def _norm(self, path: str) -> str:
        return path.replace("\\", "/").lstrip("/")

    def read_note(self, path: str, prettyPrint: bool = False) -> dict[str, Any]:
        path = self._norm(path)
        if path not in self.notes:
            raise MCPVaultError(f"File not found: {path}")
        return {"content": self.notes[path], "fm": {}}

    def write_note(
        self,
        path: str,
        content: str,
        frontmatter: dict[str, Any] | None = None,
        mode: str = "overwrite",
    ) -> dict[str, str]:
        path = self._norm(path)
        if mode == "overwrite" or path not in self.notes:
            self.notes[path] = content
        elif mode == "append":
            self.notes[path] += content
        elif mode == "prepend":
            self.notes[path] = content + self.notes[path]
        else:
            raise MCPVaultError(f"Unsupported write mode: {mode}")
        return {"message": f"Successfully wrote note: {path} (mode: {mode})"}

    def patch_note(
        self,
        path: str,
        oldString: str,
        newString: str,
        replaceAll: bool = False,
    ) -> dict[str, Any]:
        path = self._norm(path)
        if path not in self.notes:
            raise MCPVaultError(f"File not found: {path}")
        count = self.notes[path].count(oldString)
        if count == 0:
            return {"success": False, "path": path, "matchCount": 0}
        if count > 1 and not replaceAll:
            return {"success": False, "path": path, "matchCount": count}
        self.notes[path] = (
            self.notes[path].replace(oldString, newString)
            if replaceAll
            else self.notes[path].replace(oldString, newString, 1)
        )
        return {"success": True, "path": path, "matchCount": count}

    def list_directory(self, path: str = "/", prettyPrint: bool = False) -> dict[str, list[str]]:
        prefix = "" if path in {"", "/"} else self._norm(path).rstrip("/") + "/"
        dirs: set[str] = set()
        files: set[str] = set()
        for note_path in self.notes:
            if prefix and not note_path.startswith(prefix):
                continue
            rest = note_path[len(prefix) :]
            if not rest:
                continue
            if "/" in rest:
                dirs.add(rest.split("/", 1)[0])
            else:
                files.add(rest)
        return {"dirs": sorted(dirs), "files": sorted(files)}

    def read_multiple_notes(
        self,
        paths: list[str],
        includeContent: bool = True,
        includeFrontmatter: bool = True,
        prettyPrint: bool = False,
    ) -> dict[str, list[dict[str, Any]]]:
        ok: list[dict[str, Any]] = []
        err: list[dict[str, str]] = []
        for path in paths[:10]:
            path = self._norm(path)
            if path not in self.notes:
                err.append({"path": path, "error": "File not found"})
                continue
            item: dict[str, Any] = {"path": path}
            if includeFrontmatter:
                item["frontmatter"] = {}
            if includeContent:
                item["content"] = self.notes[path]
            ok.append(item)
        return {"ok": ok, "err": err}

    def search_notes(
        self,
        query: str,
        limit: int = 5,
        searchContent: bool = True,
        searchFrontmatter: bool = False,
        caseSensitive: bool = False,
        pathPrefix: str | None = None,
        excludePaths: list[str] | None = None,
        prettyPrint: bool = False,
    ) -> list[dict[str, Any]]:
        needle = query if caseSensitive else query.lower()
        results: list[dict[str, Any]] = []
        for path, content in self.notes.items():
            if pathPrefix and not path.startswith(pathPrefix):
                continue
            haystack = content if caseSensitive else content.lower()
            if needle not in haystack and needle not in (path if caseSensitive else path.lower()):
                continue
            line_no = 1
            for index, line in enumerate(content.splitlines(), start=1):
                candidate = line if caseSensitive else line.lower()
                if needle in candidate:
                    line_no = index
                    break
            results.append(
                {
                    "p": path,
                    "t": path.rsplit("/", 1)[-1],
                    "ex": content[:40],
                    "mc": haystack.count(needle),
                    "ln": line_no,
                }
            )
            if len(results) >= min(limit, 20):
                break
        return results

    def get_note_outline(self, path: str, prettyPrint: bool = False) -> list[dict[str, Any]]:
        content = self.read_note(path)["content"]
        outline = []
        for index, line in enumerate(content.splitlines(), start=1):
            if line.startswith("#"):
                level = len(line) - len(line.lstrip("#"))
                outline.append({"level": level, "text": line[level:].strip(), "line": index})
        return outline

    def read_note_lines(
        self,
        path: str,
        startLine: int,
        endLine: int,
        prettyPrint: bool = False,
    ) -> dict[str, Any]:
        lines = self.read_note(path)["content"].splitlines()
        selected = lines[startLine - 1 : endLine]
        return {"path": self._norm(path), "content": "\n".join(selected)}

    def get_frontmatter(self, path: str, prettyPrint: bool = False) -> dict[str, Any]:
        self.read_note(path)
        return {}

    def update_frontmatter(
        self,
        path: str,
        frontmatter: dict[str, Any],
        merge: bool = True,
    ) -> dict[str, str]:
        self.read_note(path)
        return {"message": f"Successfully updated frontmatter for: {self._norm(path)}"}

    def get_notes_info(self, paths: list[str], prettyPrint: bool = False) -> list[dict[str, Any]]:
        info = []
        for path in paths:
            path = self._norm(path)
            if path not in self.notes:
                info.append({"path": path, "error": f"File not found: {path}"})
            else:
                info.append(
                    {
                        "path": path,
                        "size": len(self.notes[path].encode("utf-8")),
                        "hasFrontmatter": self.notes[path].startswith("---"),
                    }
                )
        return info

    def get_vault_stats(self, recentCount: int = 5, prettyPrint: bool = False) -> dict[str, Any]:
        folders = {path.rsplit("/", 1)[0] for path in self.notes if "/" in path}
        return {"notes": len(self.notes), "folders": len(folders), "size": 0, "recent": []}

    def wiki_link(self, document: str, prettyPrint: bool = False) -> str:
        name = document.strip("[]").split("|", 1)[0]
        matches = [
            path
            for path in self.notes
            if path.rsplit("/", 1)[-1].removesuffix(".md") == name or path.removesuffix(".md") == name
        ]
        if not matches:
            raise MCPVaultError(f"Wiki link not found: {document}")
        return self.notes[sorted(matches)[0]]

    def manage_tags(self, path: str, operation: str, tags: list[str] | None = None) -> dict[str, Any]:
        self.read_note(path)
        return {"path": self._norm(path), "operation": operation, "tags": tags or [], "success": True}

    def list_all_tags(
        self,
        limit: int | None = None,
        minCount: int | None = None,
        prettyPrint: bool = False,
    ) -> list[dict[str, Any]]:
        return []

    def move_note(self, oldPath: str, newPath: str, overwrite: bool = False) -> dict[str, Any]:
        oldPath = self._norm(oldPath)
        newPath = self._norm(newPath)
        if oldPath not in self.notes:
            raise MCPVaultError(f"File not found: {oldPath}")
        if newPath in self.notes and not overwrite:
            raise MCPVaultError(f"Destination exists: {newPath}")
        self.notes[newPath] = self.notes.pop(oldPath)
        return {"success": True, "oldPath": oldPath, "newPath": newPath, "linkedFrom": []}

    def move_file(
        self,
        oldPath: str,
        newPath: str,
        confirmOldPath: str,
        confirmNewPath: str,
        overwrite: bool = False,
    ) -> dict[str, Any]:
        if confirmOldPath != oldPath or confirmNewPath != newPath:
            return {"success": False, "message": "confirmation mismatch"}
        return self.move_note(oldPath, newPath, overwrite=overwrite)

    def delete_note(
        self,
        path: str,
        confirmPath: str,
        trashMode: str = "none",
    ) -> dict[str, Any]:
        path = self._norm(path)
        if confirmPath != path:
            return {"success": False, "path": path, "message": "confirmation mismatch"}
        self.notes.pop(path, None)
        return {"success": True, "path": path, "message": f"deleted via {trashMode}"}

    def attempt_filesystem_access(self) -> None:
        self.filesystem_attempts += 1
        raise AssertionError("Skill workflow attempted filesystem vault access")
