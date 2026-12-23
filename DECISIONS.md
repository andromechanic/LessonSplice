# Decisions

- Pin Manim 0.22.1, a published patch release in the required series.
- Resolve generic sans-serif and monospace font families through Pango.
- Omit the optional Python escape hatch. Script commands are declarative.
- Render and cache scenes as individual H.264 clips, then assemble the MP4 through PyAV. Mix audio separately so unchanged pictures survive audio-only edits with the same timing.
- Use native System.Speech offline on Windows because the pyttsx3 SAPI5 driver hung when producing consecutive recordings in this environment. Keep the pyttsx3 adapter for the macOS and Linux system engines.
- Render reference images using small examples from the registry. The supplied videos use the HD preset and captions.
- Use LessonSplice as the public name and `lessonsplice` as the PyPI distribution, Python import, and CLI. New scripts use `.lesson`. The parser still opens scripts by path regardless of filename extension.
- Use MIT for the LessonSplice release. Keep the illustrated GitHub README as the source for the generated PyPI description, with the canonical repository URLs in `pyproject.toml`.
