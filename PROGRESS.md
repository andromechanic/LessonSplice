# Progress

- Milestone 1 verified on Windows with Python 3.14.6. Editable install and doctor passed inside a fresh venv. The Manim/Typst setup clip decoded to 30 frames and its final frame was inspected.
- Milestone 2 verified. Three tests passed, including shared script and API cue data and aggregated diagnostics. Inspected the draft dialogue contact sheet for Pip, Nova, captions, and the parallel gesture.
- Milestone 3 verified. Rendered and inspected the 96-cell character sheet. All eight characters and twelve moods appear, with shared rig parts and vector accessories.
- Milestone 4 verified. Five tests passed, including zone and placement checks for all three ratios. Inspected the key-frame preview with caption fitting and the title rule.
- Milestone 5 verified. Thirteen tests passed. Rendered the priority registry examples in one sampler and inspected the contact sheet. Increased the fit limit after inspecting small tables and code panels.
- Milestone 6 verified. Fifteen tests passed. Rendered the remaining visual registry examples, including a local raster fixture, using the light theme and inspected their contact sheet. The loss-curve sample exposed disconnected steep segments on discrete data, so discontinuity handling now applies only to expression plots.
- Milestone 7 verified on Windows. A 9:16 neon sample rendered with recorded speech, looping music, a sound effect, and a preserved equation. Inspected the portrait frame and checked the SRT's 2.2-second interval for a two-second recording. A second render reused the same cache files. Windows offline narration produced an MP4 through System.Speech after pyttsx3's SAPI5 path stalled.
- Milestone 8 delivered the human and AI manuals, the character sheet, the agent skill, and 76 rendered command reference images. A custom character from the manual rendered through the Python API. A selected-scene 4K render decoded at 3840 × 2160.

## AI manual trial

- A fresh agent used only the AI manual to write three scripts on cubic slope, FIFO queues, and softmax temperature. Two of three validated on the first attempt. The temperature script used `temps=0.5..1..2` as a list.
- The manual now spells out the distinction between lists and intervals and includes `temps=0.5,1,2`. A second fresh agent wrote three scripts on the same topics and all three validated on the first attempt. The final manual is 1,368 tokens using tiktoken's `o200k_base` encoding.

## HD example inspection

| Script | MP4 runtime | Script tokens |
| --- | ---: | ---: |
| `examples/gradient_descent.lesson` | 85.90 s | 400 |
| `examples/binary_search.lesson` | 89.60 s | 443 |
| `examples/attention.lesson` | 78.97 s | 382 |

Inspected decoded frames from all three 1920 × 1080 videos. Subtitle files accompany each video. Moved slope and descent readouts below the plot and made changing numeric labels switch cleanly between states after inspecting the rendered frames. Script counts use `o200k_base`.

Fresh editable installs and doctor passed on Windows with Python 3.11.16 and 3.14.6. Windows verification includes draft, HD and 4K encoding, all three aspect ratios, offline narration, audio mixing, scene caching, and the manual examples. macOS, Linux, and the optional LaTeX renderer remain unverified.

- Python 3.14.6 passed all 25 tests, including the render smoke test for every registered command.
- Python 3.11.16 passed the other 24 tests. The complete registry smoke render ran on Python 3.14.6.

## Automatic character narration

- Added `narration=auto` to the video header and automatic voice assignment to `--narrate`. LessonSplice selects installed voices in the default voice's language and gives built-in characters different speaking rates. Explicit voice choices and line recordings still take precedence.
- Verified real speech tracks from both the CLI and Python API on Windows. Also verified explicit voice overrides and that `--no-narrate` suppresses generated speech. The full suite passed all 27 tests on Python 3.14.6, and the other 26 passed on Python 3.11.16.

## Release preparation

- Prepared the MIT license, illustrated README, upstream acknowledgments, release instructions, and a GitHub Actions test matrix for the first 0.1.0 draft.
- The initial wheel and source archive passed Twine's strict check. Fresh Windows installs passed `pip check`, the version check, and doctor on Python 3.11.16 and 3.14.6. Rendered the README lesson from the installed wheel outside the repository and inspected its frames and SRT file.
- All 28 tests passed from the unpacked source distribution on Windows, including renders for every registered command. The Linux and macOS jobs are configured for GitHub Actions.

## LessonSplice rename

- Changed the public name to LessonSplice and unified the PyPI distribution, command, and Python import under `lessonsplice`. PyPI returned no project for that name at the time of the check, and GitHub's repository-name search returned zero matches.
- Updated the examples to `.lesson` and verified that existing script files still validate without renaming. Regenerated the README artwork, character sheet, and 76 command previews under the new name.
- Built the renamed wheel and source archive and passed Twine's strict checks. Installed the wheel in a fresh Windows environment, checked its version and dependencies, and rendered an MP4 with subtitles outside the project checkout. All 29 tests passed from the unpacked source archive.
