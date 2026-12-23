"""Data shared by scripts, Python callers, and the renderer."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Cue:
    command: str
    args: dict[str, Any] = field(default_factory=dict)
    slot: str | None = None
    duration: float | None = None
    parallel: bool = False
    line: int = field(default=0, compare=False)


@dataclass
class Scene:
    name: str
    keep: tuple[str, ...] = ()
    cues: list[Cue] = field(default_factory=list)
    line: int = field(default=0, compare=False)


@dataclass
class Movie:
    title: str
    size: str = "16:9"
    theme: str = "chalk"
    math: str = "typst"
    captions: bool = True
    music: str = ""
    characters: tuple[str, ...] = ()
    scenes: list[Scene] = field(default_factory=list)
    voices: dict[str, str] = field(default_factory=dict)
    root: Path = field(default_factory=Path.cwd)
    narration: str = "off"


@dataclass(frozen=True)
class Issue:
    line: int
    message: str


class ScriptError(ValueError):
    def __init__(self, issues):
        self.issues = tuple(issues)
        super().__init__("\n".join(f"{issue.line}: {issue.message}" for issue in self.issues))


@dataclass(frozen=True)
class Visual:
    kind: str
    data: dict[str, Any]
