"""Python authoring API for the same scene model as .lesson scripts."""

from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from . import commands as _commands
from .characters import CHARACTERS, SHARED
from .model import Cue, Movie, Scene, ScriptError
from .registry import COMMANDS, SLOTS, command, identifier, positive


@dataclass(frozen=True)
class Actor:
    video: "Video"
    name: str

    def say(self, text, mood="neutral", **options):
        return self.video.add("say", text, mood=mood, actor=self.name, **options)

    def act(self, action, target="", **options):
        return self.video.add("action", self.name, action, target=target, **options)

    def __getattr__(self, name):
        if name in (*SHARED, *CHARACTERS[self.name].actions):
            return lambda target="", **options: self.act(name, target, **options)
        raise AttributeError(name)


class Video:
    def __init__(self, title, *, root=None, **options):
        self.model = Movie(**command("video").bind((title,), options),
                           root=Path(root or Path.cwd()).resolve())
        self._scene = None

    def cast(self, *names):
        for name in names:
            if name not in CHARACTERS:
                raise ValueError(f"unknown character '{name}'")
        self.model.characters = tuple(dict.fromkeys((*self.model.characters, *names)))
        return tuple(Actor(self, name) for name in names)

    def voice(self, actor, name):
        self.model.voices[actor.name if isinstance(actor, Actor) else actor] = name

    @contextmanager
    def scene(self, name, *, keep=()):
        if self._scene is not None:
            raise ValueError("scene blocks cannot be nested")
        if isinstance(keep, str):
            keep = keep.split(",") if keep else ()
        scene = Scene(identifier(name), tuple(map(identifier, keep)))
        self._scene = scene
        try:
            yield self
            self.model.scenes.append(scene)
        finally:
            self._scene = None

    def add(self, name, *args, slot=None, dur=None, parallel=False, **options):
        if self._scene is None:
            raise ValueError("add cues inside a scene block")
        if name in ("video", "cast", "voice", "scene"):
            raise ValueError(f"use the Video.{name} API for this declaration")
        if slot is not None and slot not in SLOTS:
            raise ValueError(f"invalid placement '{slot}'")
        if dur is not None:
            dur = positive(dur)
            if dur > 300:
                raise ValueError("dur must be at most 300 seconds")
        cue = Cue(name, command(name).bind(args, options), slot, dur, parallel)
        self._scene.cues.append(cue)
        return cue

    def __getattr__(self, name):
        if name in COMMANDS:
            return lambda *args, **options: self.add(name, *args, **options)
        raise AttributeError(name)

    def narrate(self, text, **options):
        return self.add("say", text, **options)

    def validate(self):
        from .validate import check
        issues = check(self.model)
        if issues:
            raise ScriptError(issues)

    def render(self, output, **options):
        from .render import render
        self.validate()
        return render(self.model, output, **options)
