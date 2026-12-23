"""Generate the printed manuals and render registry reference images."""

import argparse
from array import array
import math
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import tomllib
import wave

from .characters import CHARACTERS
from .model import Movie
from .registry import COMMANDS, MISSING
from .script import parse
from .validate import compile_movie

TYPES = {
    "wording": "text", "str": "text", "identifier": "ID", "number": "finite number",
    "positive": "positive number", "count": "integer from 1 to 100", "boolean": "true / false",
    "interval": "range, e.g. -2..4", "nums": "comma-separated numbers",
    "rows": "matrix rows separated by ;", "language": "Pygments language",
}


def package_readme(root):
    metadata = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    repository = metadata["project"]["urls"]["Repository"].rstrip("/")
    readme = (root / "README.md").read_text(encoding="utf-8")

    def absolute_link(match):
        image, label, target = match.groups()
        if "://" in target or target.startswith("mailto:"):
            return match[0]
        if target.startswith("#"):
            return f"[{label}]({repository}{target})"
        route = "raw/refs/heads" if image else "blob"
        return f"{image}[{label}]({repository}/{route}/main/{target.removeprefix('./')})"

    return re.sub(r"(!?)\[([^\]\n]+)\]\(([^()\s]+)\)", absolute_link, readme)


def example_script(definition):
    example = definition.example
    if definition.name == "video":
        return example + "\nscene intro\n> A short lesson begins."
    if definition.name == "scene":
        return 'video "Command reference"\n' + example + "\n> This is a new scene."
    if definition.name in {"cast", "voice"}:
        return 'video "Command reference"\n' + example + "\nscene demo\npip: Hello!"
    if definition.name == "action":
        example = 'text diagram "Point here."\n' + example
    return 'video "Command reference"\nscene demo\n' + example


def generated_files(folder):
    folder = Path(folder)
    ai_template = (folder / "_AI_TEMPLATE.md").read_text(encoding="utf-8")
    manual_template = (folder / "_MANUAL_TEMPLATE.md").read_text(encoding="utf-8")
    signatures = "~~~text\n" + "\n".join(item.signature for item in COMMANDS.values()) + "\n~~~"
    cast = "\n".join(f"- **{actor.name.title()}**. {actor.role}. Signature actions "
                     + ", ".join(f"{action}" for action in actor.actions) + "."
                     for actor in CHARACTERS.values())
    sections = []
    for definition in COMMANDS.values():
        lines = [f"### {definition.name}", "", definition.description, "",
                 f"~~~text\n{definition.signature}\n~~~", ""]
        if definition.params:
            lines.extend(("| Parameter | Type | Default |", "| --- | --- | --- |"))
            for parameter in definition.params:
                if parameter.ref:
                    value_type = "Existing visual ID" + (f" ({parameter.ref.replace('|', ' / ')})"
                                                         if parameter.ref != "*" else "")
                elif hasattr(parameter.parse, "choices"):
                    value_type = " / ".join(parameter.parse.choices)
                else:
                    value_type = TYPES.get(parameter.parse.__name__, parameter.parse.__name__)
                default = "Required" if parameter.default is MISSING else str(parameter.default) or '""'
                lines.append(f"| {parameter.name} | {value_type.replace('|', '/')} | {default} |")
            lines.append("")
        lines.extend(("~~~lesson", example_script(definition), "~~~", "",
                      f"![{definition.name} example](previews/{definition.name}.png)"))
        sections.append("\n".join(lines))
    manual = manual_template.replace("<!-- CAST -->", cast).replace("<!-- COMMANDS -->", "\n\n".join(sections))
    files = {"AI_MANUAL.md": ai_template.replace("<!-- SIGNATURES -->", signatures),
             "MANUAL.md": manual}
    if (folder.parent / "README.md").is_file() and (folder.parent / "pyproject.toml").is_file():
        files["PYPI.md"] = package_readme(folder.parent)
    return files


def assets(folder):
    from PIL import Image, ImageDraw

    directory = Path(folder) / "assets"
    directory.mkdir(parents=True, exist_ok=True)
    with Image.new("RGB", (480, 300), "#1B3036") as image:
        draw = ImageDraw.Draw(image)
        for x in range(40, 480, 40):
            draw.line((x, 20, x, 280), fill="#36565B", width=1)
        for y in range(30, 300, 30):
            draw.line((20, y, 460, y), fill="#36565B", width=1)
        draw.line((20, 230, 460, 230), fill="#ADC3BB", width=2)
        draw.line((80, 30, 80, 280), fill="#ADC3BB", width=2)
        draw.line([(x, 230 - round((x-80)**2/720)) for x in range(80, 447)], fill="#7EE1C7", width=4)
        image.save(directory / "grid.png")
    tone = array("h", (int(4200 * math.sin(2*math.pi*440*i/16000) * (1-i/5600)) for i in range(5600)))
    with wave.open(str(directory / "tone.wav"), "wb") as stream:
        stream.setparams((1, 2, 16000, 0, "NONE", "uncompressed"))
        stream.writeframes(tone.tobytes())


def preview_reference(folder, *, quality="draft"):
    import av
    from PIL import ImageOps

    from .render import render

    folder = Path(folder).resolve()
    output = folder / "previews"
    output.mkdir(parents=True, exist_ok=True)
    assets(folder)
    movie = Movie("LessonSplice command reference", root=folder)
    for definition in COMMANDS.values():
        example = parse(example_script(definition), folder)
        scene = example.scenes[0]
        scene.name = definition.name
        movie.scenes.append(scene)
    plans, issues = compile_movie(movie)
    if issues:
        raise ValueError(f"invalid reference examples {issues}")
    counter, picks = 0, {}
    with TemporaryDirectory(dir=folder) as directory:
        keyframes = []
        clip = render(movie, Path(directory) / "reference.mp4", quality=quality,
                      keyframes=keyframes, cache=False)
        for plan in plans:
            counter += len(plan.beats)
            picks[keyframes[counter - 1]] = plan.name
        written = []
        with av.open(str(clip)) as content:
            for i, frame in enumerate(content.decode(video=0)):
                if i in picks:
                    path = output / f"{picks[i]}.png"
                    ImageOps.contain(frame.to_image(), (600, 360)).save(path)
                    written.append(path)
        if len(written) != len(plans):
            raise RuntimeError("the reference render did not yield a frame for every command")
    return written


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--folder", type=Path, default=Path("docs"))
    args.add_argument("--previews", action="store_true")
    options = args.parse_args()
    for name, text in generated_files(options.folder).items():
        (options.folder / name).write_text(text, encoding="utf-8")
    if options.previews:
        from .render import character_sheet

        print(f"Generated {len(preview_reference(options.folder))} command preview images.")
        character_sheet(options.folder / "characters.png")


if __name__ == "__main__":
    main()
