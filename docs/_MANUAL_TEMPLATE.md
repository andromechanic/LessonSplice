# LessonSplice manual

LessonSplice turns a plain-text lesson into an MP4. Characters speak through captions by default, and you can add recordings, music, or offline narration. Each render also writes an SRT subtitle file for players and editors.

## Install

Use Python 3.11 or newer. Open a terminal inside the project folder.

### Windows PowerShell

~~~powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
.\.venv\Scripts\lessonsplice.exe doctor
~~~

If the terminal has an active venv, use lessonsplice directly. Otherwise use the full executable path with the commands in this manual or run .\.venv\Scripts\python.exe -m lessonsplice. The standard installation uses Typst and Manim's PyAV-backed encoder.

### macOS

Install Python 3.11+ and, if building Cairo dependencies from source, install the native libraries with Homebrew.

~~~sh
brew install cairo pango pkg-config
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[test]"
lessonsplice doctor
~~~

### Linux

On Debian or Ubuntu, install the native build and font dependencies if pip needs to build the rendering wheels. Other distributions package Cairo, Pango, pkg-config, and Python headers under different names.

~~~sh
sudo apt install build-essential python3-dev python3-venv pkg-config libcairo2-dev libpango1.0-dev
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[test]"
lessonsplice doctor
~~~

Doctor checks that Manim loads, the font system can build text, Typst can compile an equation, and H.264 encoding is available. Windows was used to verify this release. The installation commands for macOS and Linux follow Manim's platform setup.

## First video in five minutes

1. Run lessonsplice new my_video.
2. Open my_video.lesson in a text editor. Replace the starter with this script.

~~~lesson
video "One idea at a time"
cast pip nova
scene intro
  pip [curious]: What makes an explanation work?
  title answer "One idea at a time"
  nova: Show each step when the viewer needs it.
  & nova.point answer
~~~

3. Run lessonsplice validate my_video.lesson. Read and fix any messages.
4. Run lessonsplice preview my_video.lesson and open my_video.png.
5. Run lessonsplice render my_video.lesson -q draft. Open my_video.mp4 and check the captions. Use -q hd for 1080p delivery or -q 4k for the largest preset.

## The parts of a lesson

A **video** has a title and settings. Its **scenes** divide the video into manageable beats. A **cast** names the characters you plan to use. Leave it out to use any registered character. A **visual ID** is a short name such as loss or graph. You use that name to point at the visual, highlight it, or carry it into another scene.

The top zone carries the video title. The central zone holds diagrams, code, and scene headings. Actors and captions occupy their own zones near the bottom. LessonSplice fits visuals into rows and columns. A long paragraph or very dense diagram can still shrink too far for comfortable viewing. Split a crowded scene, shorten text, or clear a visual when the lesson has moved on.

The duration of a beat is the longest cue within it. By default, dialogue timing gives viewers about 2.8 words a second and a short minimum pause. A recorded or generated voice determines the line's timing, including a short tail after the recording. Captions stay visible until the beat ends. When the next cue starts, the scene updates.

## Write .lesson scripts

- Save new scripts as `.lesson` files. The CLI also opens existing scripts by their file path. Put the video header before the first scene and quote titles and arguments containing spaces or equals signs. Use either single or double quotes and escape a matching quote with a backslash.
- Write one command per line. Indentation is for readability. A line beginning with # is a comment. Inside a multiline block, # belongs to the content.
- Write actor: text to speak. Put a mood before the colon as in pip [curious]: How? Start a line with > for narration. Put dur=3 or audio="recording.wav" at the end of a speech line.
- Write actor.action followed by an optional visual ID. For move, use left or right or supply a visual as the direction. An actor appears the first time it speaks or acts.
- Begin a cue with & to start it in the same beat as the previous cue. Create an object before referring to it, including within the same beat.
- Start multiline text with <<< at the end of a command or speech line. Close it with >>> alone on a line. Source code keeps its indentation relative to the block.
- Add @left, @right, @top, or @center to override normal placement. Add dur=2 to set the duration in seconds. wait can take a duration as its argument.
- Every new scene starts with a clean stage. Add keep=id1,id2 to reuse visuals from the previous scene. IDs only need to be unique among the currently visible objects.
- Write lists with their documented separator. Numeric lists use commas, intervals use two dots as in -2..4, and matrix rows use semicolons. Many text lists use |.
- Plot expressions use x and arithmetic such as x**2 or sin(x). Code panels show source, and run moves the highlight across line numbers.

~~~lesson
video "Read a diagram" theme=paper
cast pip nova
# Indentation is optional.
scene first
  flowchart pipeline "Read|Compute|Display" @top
  pip [curious]: Where do the results go?
  & pip.point pipeline dur=2
scene next keep=pipeline
  > The diagram can stay on screen across a scene cut.
  bullets tips <<<
    Read the input
    Check the output
  >>>
  highlight pipeline
  wait 1
~~~

## The cast

![Every built-in character in all twelve moods](characters.png)

Everybody can enter, exit, move, jump, spin, wave, nod, shake, point, look, think, celebrate, facepalm, shrug, grow, shrink, hide, show, and hold. Each actor uses the same expression system so lessons can combine any characters.

The moods are neutral, happy, excited, curious, confused, surprised, sad, worried, angry, proud, sleepy, and determined. Use a mood on a speech line and a gesture as its own cue. lessonsplice sheet writes a PNG showing every combination.

Nova explains steps calmly and Pip asks direct questions. Sage enjoys a careful proof while Byte learns by trying code. Glitch turns mistakes into teachable moments. Tensor likes ordered shapes, Grad treats optimisation like a hike, and Dot is an energetic stand-in for small pieces of data.

<!-- CAST -->

## Themes, ratios, captions and sound

chalk uses a dark teal stage with mint accents. paper uses warm light panels and dark text. neon uses a violet stage with bright cyan accents. Change the video header with theme=paper or theme=neon.

16:9 suits general video. 9:16 fits vertical shorts, and 1:1 fits square posts. In the vertical ratio use fewer simultaneous objects, short captions, and stacked placements like @top and @center.

Captions appear by default. Set captions=false to keep the frame free of burned-in text. Every MP4 still gets a sibling .srt file. Use -o FILE to choose a render or preview destination. Use --scene ID to render only one scene. LessonSplice caches encoded clips in a .lessonsplice-cache folder beside the output. Use --no-cache to rebuild every scene.

For a recording, add audio="relative/path.wav" at the end of the spoken line. For background music use music="relative/path.wav" on the header. It repeats quietly under the video. Use sfx "relative/path.wav" for individual sounds. WAV, MP3, OGG, FLAC, AIFF, and M4A are accepted. Supply audio and images from within the script's folder. You choose the files and their usage rights.

Set narration=auto on the video header or render with --narrate to generate speech during rendering. LessonSplice assigns installed voices in the system voice's language and gives each built-in character its own speaking pace. When there are fewer voices than characters, they share voices with different speaking paces. The resulting MP4 includes the speech track and caption timing based on the generated audio.

~~~lesson
video "Meet the cast" narration=auto
cast pip nova
scene hello
  pip [curious]: Can we talk through the next step?
  nova: Yes. I'll explain it while you watch.
~~~

Windows uses its installed System.Speech voices. On macOS and Linux, install the adapter with python -m pip install -e ".[voice]". It uses system voices through pyttsx3 2.99, which is MPL-2.0 licensed. macOS uses the native speech service and Linux needs eSpeak. The optional voice declaration overrides the automatic assignment by installed name or ID, and an audio= recording overrides speech generation for its line. Use --no-narrate to disable generated speech for a render.

From Python, pass narration="auto" to Video or narrate=True to render. A custom narrator can still be passed to render. Its synthesize(text, voice, output) method writes a recording and returns its Path.

## Python API

Use Video to build the same scene model in Python. Parameter names and defaults match the registry. Pass slot="left", dur=2 and parallel=True as keyword arguments.

~~~python
from lessonsplice import Video

movie = Video("How Models Learn", theme="chalk")
pip, nova = movie.cast("pip", "nova")
with movie.scene("hook"):
    pip.say("How does a model actually learn?", mood="curious")
    nova.say("By walking downhill.")
    movie.plot("loss", "(x-3)**2", x=(-1, 7))
    nova.point("loss", parallel=True)
with movie.scene("update", keep=("loss",)):
    movie.descend("loss", start=-0.5, lr=0.2, steps=10)
movie.validate()
movie.render("out.mp4", quality="hd")
~~~

## Extend LessonSplice

Register a new character from a Python script before building the video. The builder supports body shapes robot, drop, owl, cat, jagged, cube, hiker, dot and round. Choose round or screen eyes and one of antenna, backpack, glasses, laptop, sparks, grid, stick, orbit or none. Supply a six-digit hex colour. The new character can use the shared moods and gestures. Run your own Python entry point for a custom cast.

~~~python
from lessonsplice import Video, build_character

build_character("orbit", shape="round", color="#FFB7D0", accessory="antenna",
                eyes="screen", role="A space-science guest")
movie = Video("Hello from Orbit")
(orbit,) = movie.cast("orbit")
with movie.scene("intro"):
    orbit.say("Hello. Let's talk about orbital periods.", mood="happy")
    orbit.wave(parallel=True)
movie.render("orbit.mp4", quality="draft")
~~~

To add a command, declare it in the registry with add, giving it a name, category, description, working example, typed parameters, and handler. A handler receives the argument dictionary and resolved object data. Return a Visual describing what to show. Register references using ref. For visual declarations, add a view or animation in the renderer. Add numerical checks when the command computes a value, and rebuild the reference with python -m lessonsplice.docsgen --previews.

## Recipes

### Show a short proof

~~~lesson
video "Solve a linear equation" theme=paper
cast sage
scene proof
  step s <<<
  2(x+1) = 6
  x+1 = 3
  x = 2
  >>>
  sage: Divide both sides by two, then subtract one.
  & sage.point s
~~~

### Walk through an algorithm

~~~lesson
video "Find seven"
cast byte
scene search
  bsearch trace 1,3,5,7,9 7 dur=4
  byte: The target is greater than the first midpoint, so discard the left side.
~~~

### Explain an AI concept

~~~lesson
video "Softmax"
cast nova
scene logits
  softmax p 2,1,0
  nova: These illustrative scores become probabilities that add to one.
  & nova.point p
~~~

### Make a vertical short

~~~lesson
video "Read a fraction" size=9:16 theme=neon
cast pip sage
scene part
  eq e "frac(3, 4)"
  pip: Which number tells me how many pieces I have?
  sage: The three is the numerator. The four tells us how many equal pieces make the whole.
~~~

## Troubleshooting

- **unknown command 'plto'. Did you mean 'plot'?** Fix the spelling or run lessonsplice list commands.
- **'eq' uses Typst math; write frac(a, b), not \frac{a}{b}.** Change the formula to Typst, or choose math=latex if your system has LaTeX and dvisvgm.
- **unknown ID 'graph'. Create it earlier in this scene.** Check the spelling and cue order. Include it in scene keep if it was created in the preceding scene.
- **binary search needs ascending values. Sort the input first.** Feed bsearch a sorted array.
- **content cannot fit. Clear an object or start a new scene.** Use clear, keep fewer old visuals, or shorten text.
- **unclosed multiline block. Add a line containing >>>.** Put the closing marker on its own line.
- **doctor: No module named 'manim'.** Activate the intended virtual environment and run python -m pip install -e .

## Command reference

The following examples and signatures come from the registry. Each image shows a rendered frame from its example. Shared options dur and placement also apply to visual cues.

<!-- COMMANDS -->
