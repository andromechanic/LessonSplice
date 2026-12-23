"""Renderer-independent cast, expressions, and character builder."""

from dataclasses import dataclass
import re

MOODS = tuple("neutral happy excited curious confused surprised sad worried angry proud sleepy determined".split())
SHARED = tuple("enter exit move jump spin wave nod shake point look think celebrate facepalm shrug grow shrink hide show hold".split())


@dataclass(frozen=True)
class Character:
    name: str
    shape: str
    color: str
    accessory: str
    role: str
    actions: tuple[str, ...] = ()
    eyes: str = "round"
    voice: str = ""


CHARACTERS = {}
SHAPES = ("robot", "drop", "owl", "cat", "jagged", "cube", "hiker", "dot", "round")
ACCESSORIES = ("antenna", "backpack", "glasses", "laptop", "sparks", "grid", "stick", "orbit", "none")


def build_character(name, shape="round", color="#70D9C2", accessory="none",
                    role="Guest", eyes="round", voice=""):
    if not re.fullmatch(r"[a-z][a-z0-9_]*", name) or name in CHARACTERS:
        raise ValueError("Choose a new lowercase character ID.")
    if shape not in SHAPES or accessory not in ACCESSORIES or eyes not in ("round", "screen"):
        raise ValueError("Choose a supported body shape, accessory and eye style.")
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
        raise ValueError("Use a six-digit hex colour such as #70D9C2.")
    character = Character(name, shape, color, accessory, role, eyes=eyes, voice=voice)
    CHARACTERS[name] = character
    return character


for name, shape, color, accessory, role, actions, eyes in (
    ("nova", "robot", "#71DBC9", "antenna", "The AI model", "predict scan think_tokens reboot", "screen"),
    ("pip", "drop", "#FFAE76", "backpack", "The curious student", "raise_hand scratch_head aha", "round"),
    ("sage", "owl", "#D8ABF5", "glasses", "The mathematician", "chalk_write adjust_glasses qed", "round"),
    ("byte", "cat", "#85ACFA", "laptop", "The programmer", "type run debug sip_coffee", "round"),
    ("glitch", "jagged", "#F987AA", "sparks", "Bugs and hallucinations", "sneak scramble multiply squashed", "round"),
    ("tensor", "cube", "#84D6F3", "grid", "Data and shapes", "reshape split stack", "screen"),
    ("grad", "hiker", "#EAC981", "stick", "The optimisation guide", "step_down roll stuck escape", "round"),
    ("dot", "dot", "#B6E794", "orbit", "Tokens and data points", "swarm cluster line_up", "round"),
):
    CHARACTERS[name] = Character(name, shape, color, accessory, role, tuple(actions.split()), eyes)
