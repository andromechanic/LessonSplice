# Contributing to Chalkcast

Use Python 3.11 or newer. Install any native rendering libraries listed in the [manual](docs/MANUAL.md#install), then create and activate a virtual environment.

~~~shell
python -m pip install -e ".[test]"
chalkcast doctor
python -m pytest
~~~

Share a short `.chalk` script, your platform and Python version, and the output of `chalkcast doctor` when reporting a rendering issue. For changes that affect a visual or actor, include a draft preview or a representative frame.

## Source layout

| Location | Responsibility |
| --- | --- |
| `chalkcast/api.py`, `chalkcast/model.py`, `chalkcast/script.py` | Python and script entry points and their shared scene model |
| `chalkcast/registry.py`, `chalkcast/commands.py`, `chalkcast/extra_commands.py` | Command definitions, examples, and parameters |
| `chalkcast/validate.py`, `chalkcast/numerics.py`, `chalkcast/layout.py` | Script checks, teaching calculations, and placement |
| `chalkcast/render.py`, `chalkcast/render_visuals.py`, `chalkcast/render_cast.py` | Manim scenes, vector actors, and visual rendering |
| `chalkcast/audio.py`, `chalkcast/media.py` | Offline narration, local media, and MP4 assembly |
| `docs/`, `examples/`, `tests/` | Manuals, lesson sources and renders, and verification |

Declare new commands in the registry so the parser, help, and manuals share one definition. Compute values that appear in lessons and keep script input declarative. Regenerate the manuals and package description with `python -m chalkcast.docsgen` after changing templates, command definitions, or the README. Use `--previews` when command examples or their visuals change.

See the [release checklist](docs/RELEASING.md) for distribution builds.
