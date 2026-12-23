"""Parser for the compact, line-oriented LessonSplice format."""

from pathlib import Path
import re

from . import commands as _commands
from .characters import CHARACTERS
from .model import Cue, Issue, Movie, Scene, ScriptError
from .registry import SLOTS, command, identifier, positive, suggestion

SPEECH = re.compile(r"^([A-Za-z_][\w-]*)(?:\s+\[([^\]]+)\])?\s*:\s*(.*)$")
ACTION = re.compile(r"^([A-Za-z_][\w-]*)\.([A-Za-z_][\w-]*)(?:\s+|$)")
KEY = re.compile(r"[a-z_][a-z_0-9]*$")


def lex(line):
    """Split fields while retaining whether their first character was quoted."""
    fields = []
    word = []
    quote = None
    started = quoted = False
    i = 0
    while i < len(line):
        char = line[i]
        if quote:
            if char == quote:
                quote = None
            elif char == "\\" and i + 1 < len(line) and line[i + 1] in (quote, "\\"):
                i += 1
                word.append(line[i])
            else:
                word.append(char)
        elif char.isspace():
            if started:
                fields.append(("".join(word), quoted))
                word, started, quoted = [], False, False
        elif char in ("'", '"') and (not started or "".join(word).endswith("=")):
            quoted = not started
            started, quote = True, char
        else:
            started = True
            word.append(char)
        i += 1
    if quote:
        raise ValueError("unclosed quote. Close it on the same line")
    if started:
        fields.append(("".join(word), quoted))
    return fields


def options(fields):
    positional, named, slot = [], {}, None
    for value, quoted in fields:
        key, equals, argument = value.partition("=")
        if not quoted and value.startswith("@"):
            if slot is not None:
                raise ValueError("use only one placement per line")
            slot = value[1:]
            if slot not in SLOTS:
                raise ValueError(f"unknown placement '{value}'. Use @left, @right, @top or @center")
        elif not quoted and equals and KEY.fullmatch(key):
            if key in named:
                raise ValueError(f"'{key}' is supplied twice")
            named[key] = argument
        else:
            positional.append(value)
    duration = positive(named.pop("dur")) if "dur" in named else None
    if duration and duration > 300:
        raise ValueError("dur must be at most 300 seconds")
    return positional, named, slot, duration


def speech(text):
    match = re.search(r'\s+(?=(?:dur|audio)=)(?:(?:dur|audio)=(?:"[^"]*"|'
                      r"'[^']*'|\S+)(?:\s+|$))+$", text)
    if match is None:
        return text, {}
    return text[:match.start()].rstrip(), dict(value.split("=", 1) for value, _ in lex(match[0]))


def parse(text, root=None, *, validate=True):
    """Return the movie, raising a single ScriptError containing all issues."""
    movie = Movie("", root=Path(root or Path.cwd()).resolve())
    issues = []
    current = None
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        raw = lines[index].strip()
        index += 1
        lineno = index
        if not raw or raw.startswith("#"):
            continue
        parallel = raw.startswith("&")
        if parallel:
            raw = raw[1:].lstrip()
        try:
            block = None
            if raw.endswith("<<<"):
                raw = raw[:-3].rstrip()
                start = index
                while index < len(lines) and lines[index].strip() != ">>>":
                    index += 1
                if index == len(lines):
                    raise ValueError("unclosed multiline block. Add a line containing >>>")
                from textwrap import dedent
                block = dedent("\n".join(lines[start:index]))
                index += 1
            match = SPEECH.match(raw)
            actor_match = ACTION.match(raw)
            if raw.startswith(">") or match:
                actor, mood, words = match.groups() if match else ("", None, raw[1:].strip())
                words, trailing = speech(words)
                if block is not None:
                    words = "\n".join(filter(None, (words, block)))
                    block = None
                fields = [("say", False), (words, True), ("actor=" + actor, False),
                          ("mood=" + (mood or "neutral"), False)]
                fields.extend((f"{key}={value}", False) for key, value in trailing.items())
            elif actor_match:
                fields = [("action", False), *((v, True) for v in actor_match.groups())]
                fields.extend(lex(raw[actor_match.end():]))
                if len(fields) > 3 and not re.match(r"(?:@|[a-z_]+=)", fields[3][0]):
                    fields[3] = ("target=" + fields[3][0], False)
            else:
                fields = lex(raw)
            if not fields:
                raise ValueError("expected a command after &")
            name = fields[0][0]
            definition = command(name)
            args, named, slot, duration = options(fields[1:])
            if block is not None:
                args.append(block)
            if name == "cast":
                args = [" ".join(args)]
            bound = definition.bind(args, named)
            if name in ("video", "cast", "voice", "scene"):
                if parallel or slot or duration:
                    raise ValueError(f"'{name}' cannot use &, placement or dur")
            if name == "video":
                if movie.title or current:
                    raise ValueError("put one video header before the first scene")
                for key, value in bound.items():
                    setattr(movie, key, value)
            elif name == "cast":
                if current:
                    raise ValueError("move cast before the first scene")
                cast = tuple(bound["characters"].split())
                unknown = [name for name in cast if name not in CHARACTERS]
                for actor in unknown:
                    issues.append(Issue(lineno, f"unknown character '{actor}'.{suggestion(actor, CHARACTERS)}"))
                movie.characters = tuple(dict.fromkeys((*movie.characters, *cast)))
            elif name == "voice":
                if current:
                    raise ValueError("move voice before the first scene")
                if bound["character"] not in CHARACTERS:
                    raise ValueError(f"unknown character '{bound['character']}'. Use lessonsplice list characters")
                movie.voices[bound["character"]] = bound["voice"]
            elif name == "scene":
                keep = tuple(map(identifier, bound["keep"].split(","))) if bound["keep"] else ()
                current = Scene(bound["name"], keep, line=lineno)
                movie.scenes.append(current)
            elif current is None:
                raise ValueError("add a scene before this line")
            elif parallel and not current.cues:
                raise ValueError("add a cue before a parallel cue")
            else:
                current.cues.append(Cue(name, bound, slot, duration, parallel, lineno))
        except ValueError as error:
            issues.append(Issue(lineno, str(error).rstrip(".") + "."))
    if not movie.title:
        issues.append(Issue(1, 'missing video header. Start with video "Title".'))
    if not movie.scenes:
        issues.append(Issue(1, "missing scene. Add scene intro."))
    if validate:
        from .validate import check
        issues.extend(check(movie))
    if issues:
        raise ScriptError(sorted(set(issues), key=lambda issue: (issue.line, issue.message)))
    return movie


def load(path, *, validate=True):
    path = Path(path)
    return parse(path.read_text(encoding="utf-8-sig"), path.resolve().parent, validate=validate)
