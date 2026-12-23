"""Geometry and reading times independent of the rendering engine."""

from dataclasses import dataclass
import math
import re


@dataclass(frozen=True)
class Theme:
    background: str
    panel: str
    text: str
    muted: str
    accent: str
    alt: str
    warn: str


THEMES = {
    "chalk": Theme("#102025", "#1B3036", "#F3F7E8", "#ADC3BB", "#7EE1C7", "#F3C37E", "#FF9BA6"),
    "paper": Theme("#FFF8E9", "#F1E5D0", "#262640", "#55536B", "#006558", "#84420D", "#A01946"),
    "neon": Theme("#15132E", "#231F43", "#F5F1FF", "#C6BDE5", "#7AF8FF", "#F6B3FF", "#FFCF74"),
}


@dataclass(frozen=True)
class Rect:
    x: float
    y: float
    width: float
    height: float

    def overlaps(self, other):
        return (abs(self.x - other.x) < (self.width + other.width) / 2 - 1e-8
                and abs(self.y - other.y) < (self.height + other.height) / 2 - 1e-8)

    @property
    def center(self):
        return self.x, self.y, 0


@dataclass(frozen=True)
class Stage:
    width: float
    height: float = 8

    @classmethod
    def for_size(cls, size):
        return cls(8 * {"16:9": 16/9, "9:16": 9/16, "1:1": 1}[size])

    @property
    def header(self):
        return Rect(0, 3.35, self.width - .62, .8)

    @property
    def content(self):
        return Rect(0, .55, self.width - .62, 4.45)

    @property
    def actors(self):
        return Rect(0, -2.26, self.width - .62, .82)

    @property
    def captions(self):
        return Rect(0, -3.33, self.width - .62, .99)

    def positions(self, entries):
        """Pack full rows and paired columns in the content zone."""
        if not entries:
            return {}
        top = [(key, slot) for key, slot in entries if slot == "top"]
        rest = [(key, slot) for key, slot in entries if slot != "top"]
        grid = [[(key, slot)] for key, slot in top]
        pair = []
        for key, slot in rest:
            if slot == "center" or (self.width < 5 and slot is None):
                if pair:
                    grid.append(pair)
                    pair = []
                grid.append([(key, slot)])
            elif pair and (slot is None or pair[0][1] != slot):
                grid.append([*pair, (key, slot)])
                pair = []
            else:
                if pair:
                    grid.append(pair)
                pair = [(key, slot)]
        if pair:
            grid.append(pair)
        content = self.content
        gap = .16
        weights = [.46 if row[0][1] == "top" and rest else 1.0 for row in grid]
        unit = (content.height - gap * (len(grid) - 1)) / sum(weights)
        result = {}
        edge = content.y + content.height / 2
        for row, weight in zip(grid, weights):
            height = unit * weight
            y = edge - height / 2
            edge -= height + gap
            width = (content.width - gap) / 2
            for column, (key, slot) in enumerate(row):
                if slot in ("left", "right"):
                    side = -1 if slot == "left" else 1
                elif len(row) == 2:
                    other = row[1 - column][1]
                    side = {"left": 1, "right": -1}.get(other, 2 * column - 1)
                else:
                    result[key] = Rect(0, y, content.width, height)
                    continue
                result[key] = Rect(side * (width + gap) / 2, y, width, height)
        return result

    def actor_position(self, index, count):
        available = self.actors.width
        spacing = min(1.65, available / max(1, count))
        return Rect((index - (count - 1) / 2) * spacing, self.actors.y, spacing - .09, self.actors.height)


def reading_time(text):
    words = len(re.findall(r"\S+", text))
    return max(1.15, .5 + words / 2.8, .4 + len(text) / 18)


def event_seconds(event, audio_length=0):
    cue, visual = event.cue, event.visual
    if audio_length:
        return audio_length + .2
    if cue.duration is not None:
        return cue.duration
    data = visual.data
    if visual.kind == "wait":
        return data["seconds"]
    if visual.kind == "say":
        return reading_time(data["text"])
    if visual.kind in {"action", "highlight", "focus", "zoom", "morph", "clear", "transition"}:
        return .85
    if "frames" in data:
        return max(1.8, len(data["frames"]) * .55)
    text = data.get("text", "")
    return max(1.25, reading_time(text) if isinstance(text, str) and text else 0)


def frame_count(seconds, fps):
    return max(1, math.ceil(seconds * fps - 1e-7))


def warnings(movie):
    """Warn about content that fits only after substantial text reduction."""
    warnings = []
    if len(movie.title) > (54 if movie.size == "9:16" else 90):
        warnings.append((1, "the video title will be small. Consider a shorter title."))
    for scene in movie.scenes:
        for cue in scene.cues:
            text = cue.args.get("text", "")
            if cue.command == "say" and len(text) > (150 if movie.size == "9:16" else 240):
                warnings.append((cue.line, "this caption will be small. Split it into two speech lines."))
    return warnings
