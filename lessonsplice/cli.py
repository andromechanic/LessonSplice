"""Command line entry point."""

import argparse
import importlib.metadata
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from textwrap import dedent

from . import __version__
from .characters import CHARACTERS, MOODS, SHARED
from .layout import THEMES
from .model import ScriptError
from .registry import COMMANDS, command
from .script import load


STARTER = dedent('''\
    video "My first lesson"
    cast pip nova

    scene question
      pip [curious]: Where should we start?
      nova: With a question we can answer together.
    ''')


def doctor():
    try:
        from .render import check_installation

        with TemporaryDirectory() as directory:
            check_installation(directory)
    except Exception as error:
        print(f"doctor: {error}. Install with python -m pip install lessonsplice.", file=sys.stderr)
        return 1
    print(f"Python {sys.version.split()[0]} | Manim {importlib.metadata.version('manim')} | Typst, fonts and H.264 OK")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="lessonsplice")
    parser.add_argument("--version", action="version", version=f"lessonsplice {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="check the installation")
    new = sub.add_parser("new", help="write a starter script")
    new.add_argument("name", type=Path)
    for name in ("validate", "preview", "render"):
        tool = sub.add_parser(name)
        tool.add_argument("script", type=Path)
        if name != "validate":
            tool.add_argument("-o", "--output", type=Path)
        if name == "render":
            tool.add_argument("-q", "--quality", choices=("draft", "hd", "4k"), default="hd")
            tool.add_argument("--scene")
            speech = tool.add_mutually_exclusive_group()
            speech.add_argument("--narrate", action="store_true", default=None,
                                help="generate offline speech and assign voices to the cast")
            speech.add_argument("--no-narrate", dest="narrate", action="store_false",
                                help="skip generated speech even when the script enables it")
            tool.add_argument("--no-cache", action="store_true")
    listing = sub.add_parser("list")
    listing.add_argument("category", nargs="?", default="commands",
                         choices=("commands", "characters", "themes"))
    help_command = sub.add_parser("help")
    help_command.add_argument("name")
    sheet = sub.add_parser("sheet")
    sheet.add_argument("-o", "--output", type=Path, default=Path("characters.png"))
    opts = parser.parse_args(argv)
    try:
        return dispatch(opts)
    except ScriptError as error:
        for issue in error.issues:
            print(f"{opts.script}:{issue.line}: {issue.message}", file=sys.stderr)
    except (ValueError, OSError, RuntimeError) as error:
        print(f"lessonsplice: {error}", file=sys.stderr)
    return 1


def dispatch(opts):
    name = opts.command
    if name == "doctor":
        return doctor()
    if name == "new":
        path = opts.name if opts.name.suffix else opts.name.with_suffix(".lesson")
        with path.open("x", encoding="utf-8") as stream:
            stream.write(STARTER)
        print(path)
    elif name == "list":
        if opts.category == "characters":
            for character in CHARACTERS.values():
                print(f"{character.name}\t{character.role}")
            print("Moods " + ", ".join(MOODS))
        elif opts.category == "themes":
            print("\n".join(THEMES))
        else:
            print("\n".join(item.signature for item in COMMANDS.values()))
    elif name == "help":
        if opts.name in CHARACTERS:
            actor = CHARACTERS[opts.name]
            print(f"{actor.name} — {actor.role}\nActions " + ", ".join((*SHARED, *actor.actions)))
        else:
            item = command(opts.name)
            print(f"{item.signature}\n{item.description}\n\n{item.example}")
    elif name == "sheet":
        from .render import character_sheet

        print(character_sheet(opts.output))
    else:
        movie = load(opts.script)
        if name == "validate":
            print(f"{opts.script}: valid ({len(movie.scenes)} scenes)")
        elif name == "preview":
            from .render import preview
            from .layout import warnings

            for line, warning in warnings(movie):
                print(f"{opts.script}:{line}: {warning}", file=sys.stderr)

            print(preview(movie, opts.output or opts.script.with_suffix(".png")))
        elif name == "render":
            from .render import render

            default = opts.script.with_name(f"{opts.script.stem}-{opts.scene}.mp4") if opts.scene else opts.script.with_suffix(".mp4")
            print(render(movie, opts.output or default, quality=opts.quality, scene=opts.scene,
                         narrate=opts.narrate, cache=not opts.no_cache))
    return 0
