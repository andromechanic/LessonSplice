# Contributing to LessonSplice

Use Python 3.11 or newer. Install any native rendering libraries listed in the [manual](docs/MANUAL.md#install), then create and activate a virtual environment.

~~~shell
python -m pip install -e ".[test]"
lessonsplice doctor
python -m pytest
~~~

Share a short `.lesson` script, your platform and Python version, and the output of `lessonsplice doctor` when reporting a rendering issue. For changes that affect a visual or actor, include a draft preview or a representative frame.

## Source layout

| Location | Responsibility |
| --- | --- |
| `lessonsplice/api.py`, `lessonsplice/model.py`, `lessonsplice/script.py` | Python and script entry points and their shared scene model |
| `lessonsplice/registry.py`, `lessonsplice/commands.py`, `lessonsplice/extra_commands.py` | Command definitions, examples, and parameters |
| `lessonsplice/validate.py`, `lessonsplice/numerics.py`, `lessonsplice/layout.py` | Script checks, teaching calculations, and placement |
| `lessonsplice/render.py`, `lessonsplice/render_visuals.py`, `lessonsplice/render_cast.py` | Manim scenes, vector actors, and visual rendering |
| `lessonsplice/audio.py`, `lessonsplice/media.py` | Offline narration, local media, and MP4 assembly |
| `docs/`, `examples/`, `tests/` | Manuals, lesson sources and renders, and verification |

Declare new commands in the registry so the parser, help, and manuals share one definition. Compute values that appear in lessons and keep script input declarative. Regenerate the manuals and package description with `python -m lessonsplice.docsgen` after changing templates, command definitions, or the README. Use `--previews` when command examples or their visuals change.

See the [release checklist](docs/RELEASING.md) for distribution builds.
