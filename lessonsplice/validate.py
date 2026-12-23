"""Compile script cues without importing Manim."""

from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path
import re

from .characters import CHARACTERS, MOODS, SHARED
from .model import Cue, Issue, Visual
from .registry import command, suggestion

IMAGE = frozenset((".png", ".jpg", ".jpeg", ".webp"))
AUDIO = frozenset((".wav", ".mp3", ".ogg", ".flac", ".aiff", ".m4a"))


def asset(root, name, extensions):
    path = Path(name)
    if path.is_absolute() or path.drive or path.anchor or ":" in name:
        raise ValueError("use a project-relative asset path")
    full = (root / path).resolve()
    if not full.is_relative_to(root) or full.suffix.lower() not in extensions or not full.is_file():
        raise ValueError(f"'{name}' must be an existing project file ({', '.join(sorted(extensions))})")
    return full


TYPST_FUNCTIONS = set("""frac sqrt root abs norm floor ceil round binom vec mat cases
    underbrace overbrace underset overset limits cancel accent hat tilde bar
    dot ddot arrow bold upright italic cal bb frak mono sans lr mid
    sin cos tan asin acos atan log ln exp max min det gcd mod text""".split())
LATEX_FUNCTIONS = TYPST_FUNCTIONS | set("""alpha beta gamma delta epsilon theta lambda
    mu pi rho sigma tau phi psi omega Gamma Delta Theta Lambda Pi Sigma Phi Psi Omega
    sum prod int infty cdot times le leq ge geq ne neq approx partial nabla
    left right middle lvert rvert langle rangle lbrace rbrace ldots cdots
    overline underline mathrm mathbf mathit mathsf mathbb mathcal operatorname
    begin end pm mp to mapsto in notin subset subseteq cup cap forall exists""".split())


@lru_cache(maxsize=128)
def check_formula(text, mode):
    if len(text) > 800:
        raise ValueError("split this formula into several shorter equations")
    if mode == "latex":
        if re.search(r"[^a-zA-Z0-9\s\\{}()[\].,;:+*/^_&=<>|!?+-]", text):
            raise ValueError("use plain LaTeX math symbols")
        controls = re.findall(r"\\([a-zA-Z]+|.)", text)
        if any(item not in LATEX_FUNCTIONS and item not in r"\,;!{} " for item in controls):
            raise ValueError("use supported LaTeX math commands such as \\frac and \\sqrt")
        for environment in re.findall(r"\\(?:begin|end)\s*\{([^}]+)\}", text):
            if environment not in {"matrix", "pmatrix", "bmatrix", "aligned", "cases"}:
                raise ValueError("use a math-only LaTeX environment")
        return
    if "\\" in text:
        raise ValueError("'eq' uses Typst math; write frac(a, b), not \\frac{a}{b}")
    if any(char in text for char in "#$@[]\x60"):
        raise ValueError("use Typst math without markup or dollar delimiters")
    without_strings = re.sub(r'"[^"]*"', '""', text)
    for name in re.findall(r"([A-Za-z][\w.]*)\s*\(", without_strings):
        if len(name) > 1 and not name.endswith("_") and name not in TYPST_FUNCTIONS:
            raise ValueError(f"unsupported Typst math function '{name}'. Use frac, sqrt or single-letter notation")
    try:
        import typst
        typst.compile(f"$ {text} $".encode(), format="svg")
    except RuntimeError as error:
        raise ValueError(f"invalid Typst math ({str(error).splitlines()[0]}). Check the formula") from None


@dataclass(frozen=True)
class Object:
    visual: Visual
    slot: str | None
    effects: tuple[Visual, ...] = ()


@dataclass(frozen=True)
class Event:
    cue: Cue
    visual: Visual


@dataclass
class ScenePlan:
    name: str
    initial: dict[str, Object]
    beats: list[list[Event]]


def compile_movie(movie):
    issues, scenes, names = [], [], set()
    objects = {}
    if movie.music:
        try:
            asset(movie.root, movie.music, AUDIO)
        except ValueError as error:
            issues.append(Issue(1, str(error) + "."))
    if not movie.scenes:
        issues.append(Issue(1, "add at least one scene."))
    for scene in movie.scenes:
        line = scene.line or 1
        if scene.name in names:
            issues.append(Issue(line, f"duplicate scene '{scene.name}'. Choose another ID."))
        names.add(scene.name)
        for key in scene.keep:
            if key not in objects:
                issues.append(Issue(line, f"cannot keep unknown ID '{key}'. Create it in the preceding scene."))
        objects = {key: objects[key] for key in scene.keep if key in objects}
        plan = ScenePlan(scene.name, dict(objects), [])
        scenes.append(plan)
        for cue in scene.cues:
            try:
                if cue.parallel and not plan.beats:
                    raise ValueError("add a cue before a parallel cue")
                if cue.parallel and cue.command == "say" and sum(
                    x.visual.kind == "say" for x in plan.beats[-1]
                ) >= 2:
                    raise ValueError("use at most two simultaneous caption lines")
                event = compile_cue(movie, cue, objects)
                if cue.parallel:
                    plan.beats[-1].append(event)
                else:
                    plan.beats.append([event])
            except (ValueError, ArithmeticError) as error:
                issues.append(Issue(cue.line or line, str(error).rstrip(".") + "."))
    return scenes, issues


def compile_cue(movie, cue, objects):
    definition = command(cue.command)
    args = dict(cue.args)
    for parameter in definition.params:
        if not parameter.ref:
            continue
        target = args[parameter.name]
        if target not in objects:
            raise ValueError(f"unknown ID '{target}'.{suggestion(target, objects) or ' Create it earlier in this scene'}")
        if parameter.ref != "*" and objects[target].visual.kind not in parameter.ref.split("|"):
            raise ValueError(f"'{target}' must refer to {parameter.ref.replace('|', ' or ')}")
    if definition.creates:
        key = args.pop("id")
        if key in objects:
            raise ValueError(f"ID '{key}' already exists. Use a different ID or clear it first")
        if len(objects) >= 6:
            raise ValueError("content cannot fit. Clear an object or start a new scene")
    if cue.command in ("say", "action"):
        actor = args["actor"]
        if actor and actor not in CHARACTERS:
            raise ValueError(f"unknown character '{actor}'.{suggestion(actor, CHARACTERS)}")
        if actor and movie.characters and actor not in movie.characters:
            raise ValueError(f"'{actor}' is missing from the cast. Add it to the cast line")
        if cue.command == "say":
            if args["mood"] not in MOODS:
                raise ValueError(f"unknown mood '{args['mood']}'.{suggestion(args['mood'], MOODS)}")
            if len(args["text"]) > 360:
                raise ValueError("caption cannot fit. Split this speech into shorter lines")
            if args["audio"]:
                args["audio"] = str(asset(movie.root, args["audio"], AUDIO))
        else:
            actions = (*SHARED, *CHARACTERS[actor].actions)
            if args["action"] not in actions:
                raise ValueError(f"unknown action '{args['action']}' for {actor}.{suggestion(args['action'], actions)}")
            if args["target"] and args["target"] not in objects and args["target"] not in ("left", "right", "top", "center"):
                raise ValueError(f"unknown ID '{args['target']}'. Create it before the action")
    if cue.command in ("eq", "step"):
        if cue.command == "eq" and len(args["text"].splitlines()) != 1:
            raise ValueError("use step for a multi-line derivation")
        for equation in args["text"].splitlines():
            if equation.strip():
                check_formula(equation, movie.math)
        args["math"] = movie.math
    if cue.command == "vector" and (len(args["values"]) != 2 or not any(args["values"])):
        raise ValueError("provide a nonzero two-dimensional vector such as 3,2")
    if cue.command in ("title", "text", "callout", "box") and len(args["text"]) > 420:
        raise ValueError("text cannot fit. Split it across smaller visuals")
    if cue.command == "image":
        from PIL import Image, UnidentifiedImageError

        path = asset(movie.root, args["file"], IMAGE)
        try:
            with Image.open(path, formats=("PNG", "JPEG", "WEBP")) as image:
                image.verify()
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
            raise ValueError("use a valid PNG, JPEG or WebP image") from None
        args["file"] = str(path)
    if cue.command == "table":
        rows = args["text"].split(";")
        counts = [len(row.split("|")) for row in rows]
        if len(set(counts)) != 1 or len(rows) > 12 or max(counts) > 8:
            raise ValueError("use up to twelve rows with the same number of columns (maximum eight)")
    if cue.command in ("flowchart", "bullets", "linkedlist", "timeline"):
        from .commands import words
        words(args["text"])
    if cue.command == "sfx":
        args["file"] = str(asset(movie.root, args["file"], AUDIO))
    visual = definition.handler(args, {key: obj.visual for key, obj in objects.items()})
    if definition.creates:
        visual = Visual(visual.kind, {**visual.data, "id": key})
        objects[key] = Object(visual, cue.slot or ("top" if visual.kind == "title" else None))
    elif visual.kind == "clear":
        target = visual.data["target"]
        if target == "all":
            objects.clear()
        elif target in objects:
            del objects[target]
        else:
            raise ValueError(f"unknown ID '{target}'. Use an existing ID or all")
    elif visual.kind == "morph":
        source, target = visual.data["source"], visual.data["target"]
        if source == target:
            raise ValueError("morph needs two different IDs")
        del objects[source]
    elif visual.kind in {"run", "descend", "tangent", "area", "riemann", "forward", "backprop"}:
        target = visual.data["target"]
        objects[target] = replace(objects[target], effects=(visual,))
    return Event(cue, visual)


def check(movie):
    return compile_movie(movie)[1]
