# Working on LessonSplice

Read SPEC.md for the product contract and PROGRESS.md for verified work.

- Use Python 3.11 or later. Create a venv and run `python -m pip install -e ".[test]"`.
- Check installation with `lessonsplice doctor` and run `python -m pytest`.
- Use `lessonsplice validate FILE`, `lessonsplice preview FILE` and `lessonsplice render FILE -q draft`.
- Keep the script and Python API on the same scene model. Declare commands in the registry.
- Keep Manim in the renderer. Never execute code or unrestricted script expressions.
- Compute teaching values and mark illustrative inputs and results on screen.
- Inspect sample frames and record verification after each milestone.
