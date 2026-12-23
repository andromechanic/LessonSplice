"""Built-in command registry and portable command handlers."""

from .model import Visual
from .registry import (
    Parameter as P, add, boolean, choice, count, identifier, interval, number,
    nums, positive, reference as ref, rows, wording,
)

ID = P("id", identifier)
TITLE = P("title")

add("video", "Script", "Set the title and video options.", 'video "A short lesson"', TITLE,
    P("size", choice("16:9", "9:16", "1:1"), "16:9"),
    P("theme", choice("chalk", "paper", "neon"), "chalk"),
    P("math", choice("typst", "latex"), "typst"),
    P("captions", boolean, True), P("music", str, ""), creates=False)
add("cast", "Script", "Declare actors used in the video.", "cast pip nova",
    P("characters"), creates=False)
add("scene", "Script", "Start a scene and optionally retain objects.", "scene intro",
    P("name", identifier), P("keep", str, ""), creates=False)
add("voice", "Script", "Assign an installed voice to a character.", 'voice pip "Voice name"',
    P("character", identifier), P("voice"), creates=False)
add("say", "Script", "Speak or narrate a caption.", "pip [curious]: What happens next?",
    P("text"), P("actor", str, ""), P("mood", str, "neutral"), P("audio", str, ""), creates=False)
add("action", "Script", "Animate a character.", "pip.point diagram",
    P("actor", identifier), P("action", identifier), P("target", str, ""), creates=False)
