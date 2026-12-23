# Build LessonSplice: make explainer videos from code

You are a senior Python engineer. Build **LessonSplice**, a Python package and CLI that turns short text scripts into animated videos about **math, coding and AI**, presented by a cast of original cartoon characters. Two kinds of users will write these scripts: people, and AI models that must use as few tokens as possible.

## 0. How to work

1. Read this whole file first. Write `PLAN.md`, then start building without waiting for approval.
2. In the first milestone, create a short `AGENTS.md` (under 100 lines): setup and test commands, core rules, and pointers to `SPEC.md` and `PROGRESS.md`.
3. Work through the milestones in section 12 in order. After each: run tests, render a sample, look at the output frames yourself, fix problems, commit, update `PROGRESS.md`.
4. Do not rely on memory for library APIs. Check the installed package source or current official docs, especially Manim's `Code` and Typst classes, which changed in recent releases.
5. Make reasonable decisions yourself and log them in `DECISIONS.md`. Ask me only if you are truly blocked.
6. Never call something done unless you ran it. No stubs that pretend to work. If a feature fails, say so in `PROGRESS.md`.

## 1. Tech stack

- Python 3.11+, installable with `pip install -e .`
- Manim Community 0.22.x as the rendering engine, pinned to an exact version
- Math through Manim's Typst support (`manim[typst]`), so LaTeX is **not** required. Offer `math=latex` as an option when TeX is installed.
- Pygments for code highlighting
- pytest for tests
- Keep other dependencies few, permissively licensed and pinned
- Must work on Windows, macOS and Linux. Fonts must be bundled (with licences) or have reliable fallbacks.

## 2. Architecture

```
.lesson script ─┐
               ├─> Scene model (plain dataclasses) ─> layout + timing ─> Manim renderer ─> MP4
Python API ────┘
```

- The script and the Python API must produce the **same** scene model. Manim code stays inside the renderer.
- **One command registry.** Every command is declared once: name, parameters, types, defaults, one-line description, example, handler. The parser, validator, `help` output and reference docs are all generated from it, so they cannot drift apart.
- Suggested folders: `lessonsplice/{core,script,layout,characters,visuals/{basic,math,code,ai},audio,render,cli}`, `tests/`, `examples/`, `docs/`.

## 3. The `.lesson` script language

This is the most important part. It must be tiny, readable and forgiving.

```
video "How Models Learn" size=16:9 theme=chalk
cast pip nova

scene hook
  pip [curious]: How does a model actually learn?
  nova: By walking downhill.

scene loss
  eq L "L(w) = (w - 3)^2"
  plot g "(x-3)**2" x=-1..7
  nova: This curve is the model's error.
  descend g start=-0.5 lr=0.2 steps=10
  & pip.point g
  pip [surprised]: The steps get smaller!
  highlight L
```

Rules:

- One command per line. Indentation is optional and only for readability.
- `name: text` is speech. `name [mood]: text` sets the mood.
- `name.action args` makes a character act.
- `> text` is narration with no character.
- For visual commands, the first argument is an id that later lines can refer to.
- A leading `&` runs the line at the same time as the previous one.
- Multi-line input goes between `<<<` and a line containing only `>>>`.
- `#` at the start of a line is a comment.
- **No coordinates needed.** An optional `@left`, `@right`, `@top` or `@center` overrides automatic placement.
- **No timings needed.** Durations come from text length and animation type. `dur=2` overrides.
- A character enters automatically the first time it speaks or acts.
- Each `scene` starts clean unless it says `keep=id1,id2`.

Token target: a 60-second video needs a script under about 600 tokens.

## 4. The cast

Draw all characters in code from vector shapes, with no image files. They must be **original designs**: do not imitate existing mascots or the characters of any channel, studio or brand.

| id | Look | Role | Signature actions |
|---|---|---|---|
| `nova` | small round robot, screen face | the AI model | predict, scan, think_tokens, reboot |
| `pip` | droplet-shaped student with backpack | asks the questions | raise_hand, scratch_head, aha |
| `sage` | owl with round glasses | mathematician | chalk_write, adjust_glasses, qed |
| `byte` | cat in a hoodie with laptop | programmer | type, run, debug, sip_coffee |
| `glitch` | jagged little gremlin | bugs, errors, hallucinations | sneak, scramble, multiply, squashed |
| `tensor` | cube with a grid on each face | data and shapes | reshape, split, stack |
| `grad` | round hiker with a walking stick | optimisation | step_down, roll, stuck, escape |
| `dot` | tiny dot that can become many | tokens and data points | swarm, cluster, line_up |

**Shared actions** (all characters): enter, exit, move, jump, spin, wave, nod, shake, point, look, think, celebrate, facepalm, shrug, grow, shrink, hide, show, hold.

**Moods**: neutral, happy, excited, curious, confused, surprised, sad, worried, angry, proud, sleepy, determined.

Implementation:

- One base `Character` rig with named parts (body, eyes, pupils, brows, mouth, arms, accessory). Shared actions and moods are written once and inherited.
- Idle blinking and gentle breathing. Mouth moves during speech. Eyes follow the thing being discussed.
- A character builder so users can define new characters from body shapes, colours, eyes and accessories, with no engine changes. Include a worked example.
- `lessonsplice sheet` renders every character in every mood to PNG. Inspect it and keep improving until each character is recognisable, consistent and appealing.

## 5. Visual commands

Build the items marked ★ first. Then build the rest.

**Basics:** title★, text★, bullets★, callout★, arrow★, box★, image, table★, compare, timeline, flowchart★, highlight★, morph★ (turn one object into another), zoom★, focus, clear★, wait★, transition.

**Math:** eq★, step (derive an equation line by line)★, plot★, tangent, area, riemann, limit, numberline, vector★, matrix★, matmul★, lintransform (deform a grid by a matrix), geometry (points, lines, polygons, circles, angles), graph (nodes and edges), dist (histogram, bell curve), prob_tree.

**Code:** code★, run (step through highlighted lines)★, diff, terminal★, vars (watch values change), array★, stack, queue, linkedlist, tree★, hashmap, sort, bsearch★, recursion, bigo (growth curves).

**AI:** neuralnet★, forward★, backprop, descend★, losscurve, tokens★, embed (2D embedding map), attend★, softmax★, temperature, transformer (block diagram), convolve, decision_boundary, kmeans, overfit, confusion, diffusion, rag, agent_loop, gridworld.

Accuracy rules, because these videos teach:

- Numbers on screen must be **computed**, not typed to look plausible. Gradient descent takes real steps, softmax shows real values, sorting and search run the real algorithm.
- Data that is invented for illustration (for example attention weights) is labelled "illustrative" on screen.
- Add unit tests for the maths behind each visual.

Safety rules, because AI-written scripts will be run:

- A `.lesson` file must not be able to execute arbitrary Python, read files outside the project or use the network.
- Parse expressions such as `(x-3)**2` with a restricted AST evaluator, never `eval`.
- Code shown with `code` is displayed, not executed.
- A `py <<< >>>` escape hatch may exist only behind an explicit `--allow-python` flag.

## 6. Layout, style and timing

- Zones: title at the top, content in the middle, characters and captions at the bottom.
- Auto-fit long text and large objects. Nothing may overlap or leave the frame by accident.
- Aspect ratios 16:9, 9:16 and 1:1, each with its own layout rules.
- Themes: `chalk` (dark, default), `paper` (light), `neon`. Colours have consistent meanings, and text contrast is high.
- Smooth easing, short pauses after key ideas, and at least enough time to read every text at a comfortable pace.

## 7. Audio and captions

- Captions are on by default. Export `.srt` with every render.
- Silent by default. Provide a narration adapter so a voice engine can be plugged in, and ship one free offline engine as an optional extra (check its licence and installation first; Kokoro is a candidate).
- Each character can have its own voice. Users can also attach their own recordings to lines.
- When audio exists, its real length drives the timing.
- Optional background music and sound effects from user-supplied files. Do not bundle copyrighted audio.

## 8. CLI and Python API

```
lessonsplice doctor                  # check the installation
lessonsplice new my_video            # starter script
lessonsplice validate v.lesson        # fast, no rendering
lessonsplice preview v.lesson         # contact sheet PNG of key frames + layout warnings
lessonsplice render v.lesson -q draft|hd|4k
lessonsplice render v.lesson --scene loss
lessonsplice list [characters|commands|themes]
lessonsplice help plot               # short help for one command only
lessonsplice sheet                   # character sheet
```

Errors are short, one per line, with a line number and a fix:

```
v.lesson:12: unknown command 'plto'. Did you mean 'plot'?
v.lesson:18: 'eq' uses Typst math; write frac(a, b), not \frac{a}{b}.
```

`validate` catches unknown commands, ids and characters, wrong parameters, bad maths and content that cannot fit. Report all errors in one run.

Cache unchanged scenes so that editing one scene does not re-render the whole video.

The Python API mirrors the script:

```python
from lessonsplice import Video

v = Video("How Models Learn", theme="chalk")
pip, nova = v.cast("pip", "nova")
with v.scene("hook"):
    pip.say("How does a model actually learn?", mood="curious")
    nova.say("By walking downhill.")
v.render("out.mp4")
```

## 9. Human manual: `docs/MANUAL.md`

Very detailed, in plain English, for someone who has never used the tool and knows little Python. Include:

1. Installation for Windows, macOS and Linux, with `doctor`
2. First video in five minutes
3. Ideas: video, scene, cast, ids, zones, timing
4. The script language, with every rule and an example
5. Every character: picture, personality, all actions and moods
6. Every command: what it does, parameters, defaults, example script and a preview image (generated from the registry)
7. Themes, layout, aspect ratios, captions, narration and music
8. The Python API
9. How to add a command and a character
10. Recipes: proof, algorithm walkthrough, AI concept, vertical short
11. Troubleshooting with real error messages and fixes

A test must extract every script example from the manual and validate it.

## 10. AI manual: `docs/AI_MANUAL.md`

Written for an AI model that has seen nothing else. **Maximum 3,000 tokens**, enforced by a test (use a tokenizer if available, otherwise characters ÷ 4). Include:

- The workflow: write script, `validate`, fix, `preview`, `render`
- The grammar in a few lines
- Characters and moods in compact form
- Every command as a one-line signature (generated from the registry)
- Typst math essentials and the differences from LaTeX
- Three short complete examples (math, coding, AI)
- Common mistakes
- Rules for saving tokens: write `.lesson` instead of Python, rely on defaults, call `help <command>` only when needed, edit only the failing lines

If the full signature list will not fit in the budget, keep the ★ commands in the manual and let `list` and `help` cover the rest.

Also create `skills/lessonsplice/SKILL.md`, a very short agent skill that points to the AI manual.

**Test the AI manual for real.** If you can start a fresh subagent, give it only `AI_MANUAL.md` and ask for three videos on new topics. Record how many validate on the first try, fix whatever confused it, and repeat. If you cannot, say this was not tested.

## 11. Example videos

Ship three polished examples of 60 to 90 seconds, with scripts and rendered MP4s:

1. How gradient descent works (`pip`, `nova`, `grad`)
2. Binary search (`byte`, `tensor`, `glitch`)
3. What attention does in a language model (`pip`, `nova`, `sage`)

## 12. Milestones

1. Setup, pinned dependencies, `AGENTS.md`, `doctor`, one rendered test clip
2. Command registry, parser, validator, scene model, `nova` and `pip` speaking, end-to-end render
3. All eight characters, moods, actions, character sheet
4. Layout, automatic timing, themes, captions, `preview`
5. ★ visuals: basics, then math, code, AI
6. Remaining visuals
7. Narration, music, caching, aspect ratios
8. Manuals, skill, examples, AI manual test

## 13. Definition of done

- In a fresh virtual environment, install and `doctor` succeed
- All tests pass, including parser, validator, layout overlap, maths, docs examples and AI manual size
- Every command in the registry renders in a smoke test
- The three examples render, and you have inspected their frames for overlaps, clipping and unreadable text
- Your final report lists what works, what does not, which operating systems you actually tested, and the measured script size of each example
