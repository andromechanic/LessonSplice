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

- **Nova**. The AI model. Signature actions predict, scan, think_tokens, reboot.
- **Pip**. The curious student. Signature actions raise_hand, scratch_head, aha.
- **Sage**. The mathematician. Signature actions chalk_write, adjust_glasses, qed.
- **Byte**. The programmer. Signature actions type, run, debug, sip_coffee.
- **Glitch**. Bugs and hallucinations. Signature actions sneak, scramble, multiply, squashed.
- **Tensor**. Data and shapes. Signature actions reshape, split, stack.
- **Grad**. The optimisation guide. Signature actions step_down, roll, stuck, escape.
- **Dot**. Tokens and data points. Signature actions swarm, cluster, line_up.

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

### video

Set the title and video options.

~~~text
video title [size=16:9] [theme=chalk] [math=typst] [captions=True] [music=""] [narration=off]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| title | text | Required |
| size | 16:9 / 9:16 / 1:1 | 16:9 |
| theme | chalk / paper / neon | chalk |
| math | typst / latex | typst |
| captions | true / false | True |
| music | text | "" |
| narration | off / auto | off |

~~~lesson
video "A short lesson"
scene intro
> A short lesson begins.
~~~

![video example](previews/video.png)

### cast

Declare actors used in the video.

~~~text
cast characters
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| characters | text | Required |

~~~lesson
video "Command reference"
cast pip nova
scene demo
pip: Hello!
~~~

![cast example](previews/cast.png)

### scene

Start a scene and optionally retain objects.

~~~text
scene name [keep=""]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| name | ID | Required |
| keep | text | "" |

~~~lesson
video "Command reference"
scene intro
> This is a new scene.
~~~

![scene example](previews/scene.png)

### voice

Assign an installed voice to a character.

~~~text
voice character voice
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| character | ID | Required |
| voice | text | Required |

~~~lesson
video "Command reference"
voice pip "Voice name"
scene demo
pip: Hello!
~~~

![voice example](previews/voice.png)

### say

Speak or narrate a caption.

~~~text
say text [actor=""] [mood=neutral] [audio=""]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| text | text | Required |
| actor | text | "" |
| mood | text | neutral |
| audio | text | "" |

~~~lesson
video "Command reference"
scene demo
pip [curious]: What happens next?
~~~

![say example](previews/say.png)

### action

Animate a character.

~~~text
action actor action [target=""]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| actor | ID | Required |
| action | ID | Required |
| target | text | "" |

~~~lesson
video "Command reference"
scene demo
text diagram "Point here."
pip.point diagram
~~~

![action example](previews/action.png)

### title

Give a scene its own large heading.

~~~text
title id text
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| text | text | Required |

~~~lesson
video "Command reference"
scene demo
title t "A smaller question"
~~~

![title example](previews/title.png)

### text

Show a short piece of text.

~~~text
text id text
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| text | text | Required |

~~~lesson
video "Command reference"
scene demo
text t "One idea at a time."
~~~

![text example](previews/text.png)

### bullets

List items separated by | or line breaks.

~~~text
bullets id text
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| text | text | Required |

~~~lesson
video "Command reference"
scene demo
bullets b "Read|Run|Review"
~~~

![bullets example](previews/bullets.png)

### callout

Emphasize a takeaway, tip, or warning.

~~~text
callout id text [tone=note]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| text | text | Required |
| tone | note / tip / warning | note |

~~~lesson
video "Command reference"
scene demo
callout c "Check the boundary" tone=warning
~~~

![callout example](previews/callout.png)

### arrow

Draw an arrow between two labels.

~~~text
arrow id start end
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| start | text | Required |
| end | text | Required |

~~~lesson
video "Command reference"
scene demo
arrow a "Input" "Output"
~~~

![arrow example](previews/arrow.png)

### box

Put a border around a label.

~~~text
box id text
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| text | text | Required |

~~~lesson
video "Command reference"
scene demo
box b "Hidden state"
~~~

![box example](previews/box.png)

### table

Show rows separated by ; and columns by |.

~~~text
table id text
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| text | text | Required |

~~~lesson
video "Command reference"
scene demo
table t "Name|Value;A|12;B|8"
~~~

![table example](previews/table.png)

### flowchart

Connect stages in the order given.

~~~text
flowchart id text
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| text | text | Required |

~~~lesson
video "Command reference"
scene demo
flowchart f "Read|Compute|Display"
~~~

![flowchart example](previews/flowchart.png)

### highlight

Draw a temporary outline around an object.

~~~text
highlight target
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| target | Existing visual ID | Required |

~~~lesson
video "Command reference"
scene demo
text a Look
highlight a
~~~

![highlight example](previews/highlight.png)

### morph

Transform the source into an existing destination ID.

~~~text
morph source target
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| source | Existing visual ID | Required |
| target | Existing visual ID | Required |

~~~lesson
video "Command reference"
scene demo
text a Start
text b Finish
morph a b
~~~

![morph example](previews/morph.png)

### zoom

Briefly enlarge the object inside its zone.

~~~text
zoom target
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| target | Existing visual ID | Required |

~~~lesson
video "Command reference"
scene demo
text a Detail
zoom a
~~~

![zoom example](previews/zoom.png)

### clear

Remove an object, or clear every visual.

~~~text
clear [target=all]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| target | text | all |

~~~lesson
video "Command reference"
scene demo
text a Temporary
clear a
~~~

![clear example](previews/clear.png)

### wait

Pause for the given number of seconds.

~~~text
wait seconds
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| seconds | positive number | Required |

~~~lesson
video "Command reference"
scene demo
wait 1
~~~

![wait example](previews/wait.png)

### eq

Typeset a math expression without delimiters.

~~~text
eq id text
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| text | text | Required |

~~~lesson
video "Command reference"
scene demo
eq e "frac(a, b)"
~~~

![eq example](previews/eq.png)

### step

Reveal a derivation one equation per line.

~~~text
step id text
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| text | text | Required |

~~~lesson
video "Command reference"
scene demo
step s <<<
2(x+1) = 6
x = 2
>>>
~~~

![step example](previews/step.png)

### plot

Plot a restricted arithmetic expression in x.

~~~text
plot id expr [x=-5..5] [xlabel=x] [ylabel=y]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| expr | text | Required |
| x | range, e.g. -2..4 | (-5, 5) |
| xlabel | text | x |
| ylabel | text | y |

~~~lesson
video "Command reference"
scene demo
plot g "(x-3)**2" x=-1..7
~~~

![plot example](previews/plot.png)

### vector

Draw a vector from the origin.

~~~text
vector id values
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| values | comma-separated numbers | Required |

~~~lesson
video "Command reference"
scene demo
vector v 3,2
~~~

![vector example](previews/vector.png)

### matrix

Show a matrix from comma-separated cells and semicolon-separated rows.

~~~text
matrix id values
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| values | matrix rows separated by ; | Required |

~~~lesson
video "Command reference"
scene demo
matrix a "1,2;3,4"
~~~

![matrix example](previews/matrix.png)

### matmul

Multiply two existing matrices.

~~~text
matmul id a b
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| a | Existing visual ID (matrix / matmul) | Required |
| b | Existing visual ID (matrix / matmul) | Required |

~~~lesson
video "Command reference"
scene demo
matrix a "1,2;3,4"
matrix b "2,0;0,2"
matmul c a b
~~~

![matmul example](previews/matmul.png)

### code

Show syntax-highlighted source code.

~~~text
code id text [lang=python]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| text | text | Required |
| lang | Pygments language | python |

~~~lesson
video "Command reference"
scene demo
code c lang=python <<<
x = 3
print(x)
>>>
~~~

![code example](previews/code.png)

### run

Highlight code lines in order using a comma-separated line list.

~~~text
run target [lines=""]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| target | Existing visual ID (code) | Required |
| lines | text | "" |

~~~lesson
video "Command reference"
scene demo
code c lang=python <<<
x = 3
print(x)
>>>
run c lines=1,2
~~~

![run example](previews/run.png)

### terminal

Show a transcript in a terminal panel.

~~~text
terminal id text
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| text | text | Required |

~~~lesson
video "Command reference"
scene demo
terminal t <<<
$ python demo.py
42
>>>
~~~

![terminal example](previews/terminal.png)

### array

Show values in indexed cells.

~~~text
array id values
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| values | comma-separated numbers | Required |

~~~lesson
video "Command reference"
scene demo
array a 2,4,8,16
~~~

![array example](previews/array.png)

### tree

Show a complete binary tree in level order.

~~~text
tree id text
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| text | text | Required |

~~~lesson
video "Command reference"
scene demo
tree t "root|left|right|leaf"
~~~

![tree example](previews/tree.png)

### bsearch

Run binary search on sorted values.

~~~text
bsearch id values target
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| values | comma-separated numbers | Required |
| target | finite number | Required |

~~~lesson
video "Command reference"
scene demo
bsearch b 1,3,5,7,9 7
~~~

![bsearch example](previews/bsearch.png)

### neuralnet

Draw a dense network with illustrative weights.

~~~text
neuralnet id sizes
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| sizes | comma-separated numbers | Required |

~~~lesson
video "Command reference"
scene demo
neuralnet n 2,3,1
~~~

![neuralnet example](previews/neuralnet.png)

### forward

Compute sigmoid activations layer by layer.

~~~text
forward target inputs
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| target | Existing visual ID (neuralnet) | Required |
| inputs | comma-separated numbers | Required |

~~~lesson
video "Command reference"
scene demo
neuralnet n 2,3,1
forward n 1,0.5
~~~

![forward example](previews/forward.png)

### descend

Take gradient descent steps on an existing plot.

~~~text
descend target [start=0.0] [lr=0.2] [steps=8]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| target | Existing visual ID (plot) | Required |
| start | finite number | 0.0 |
| lr | positive number | 0.2 |
| steps | integer from 1 to 100 | 8 |

~~~lesson
video "Command reference"
scene demo
plot g "(x-3)**2" x=-1..7
descend g start=-0.5 lr=0.2 steps=10
~~~

![descend example](previews/descend.png)

### tokens

Show illustrative word and punctuation tokenisation.

~~~text
tokens id text
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| text | text | Required |

~~~lesson
video "Command reference"
scene demo
tokens t "Models read tokens."
~~~

![tokens example](previews/tokens.png)

### attend

Compute scaled dot-product attention from token vectors.

~~~text
attend id text [queries=""] [keys=""] [illustrative=False]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| text | text | Required |
| queries | text | "" |
| keys | text | "" |
| illustrative | true / false | False |

~~~lesson
video "Command reference"
scene demo
attend a "we|read|books"
~~~

![attend example](previews/attend.png)

### softmax

Convert logits to probabilities.

~~~text
softmax id logits [temp=1.0]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| logits | comma-separated numbers | Required |
| temp | positive number | 1.0 |

~~~lesson
video "Command reference"
scene demo
softmax s 2,1,0
~~~

![softmax example](previews/softmax.png)

### image

Display a project-local raster image.

~~~text
image id file
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| file | text | Required |

~~~lesson
video "Command reference"
scene demo
image i "assets/grid.png"
~~~

![image example](previews/image.png)

### compare

Compare two explanations side by side.

~~~text
compare id left right
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| left | text | Required |
| right | text | Required |

~~~lesson
video "Command reference"
scene demo
compare c "Training" "Inference"
~~~

![compare example](previews/compare.png)

### timeline

Place milestones in the order listed.

~~~text
timeline id text
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| text | text | Required |

~~~lesson
video "Command reference"
scene demo
timeline t "Idea|Prototype|Launch"
~~~

![timeline example](previews/timeline.png)

### focus

Temporarily dim other visuals.

~~~text
focus target
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| target | Existing visual ID | Required |

~~~lesson
video "Command reference"
scene demo
text a Detail
text b Context
focus a
~~~

![focus example](previews/focus.png)

### transition

Briefly fade the stage through the background.

~~~text
transition [style=fade]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| style | fade / cut | fade |

~~~lesson
video "Command reference"
scene demo
transition dur=1
~~~

![transition example](previews/transition.png)

### sfx

Play a project-local sound effect.

~~~text
sfx file [volume=0.7]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| file | text | Required |
| volume | positive number | 0.7 |

~~~lesson
video "Command reference"
scene demo
sfx "assets/tone.wav"
~~~

![sfx example](previews/sfx.png)

### tangent

Estimate a tangent slope by central differences.

~~~text
tangent target [at=0.0]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| target | Existing visual ID (plot) | Required |
| at | finite number | 0.0 |

~~~lesson
video "Command reference"
scene demo
plot g "x**2"
tangent g at=1
~~~

![tangent example](previews/tangent.png)

### area

Shade a signed integral with its midpoint estimate.

~~~text
area target x
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| target | Existing visual ID (plot) | Required |
| x | range, e.g. -2..4 | Required |

~~~lesson
video "Command reference"
scene demo
plot g "x**2"
area g 0..2
~~~

![area example](previews/area.png)

### riemann

Show signed midpoint rectangles and their sum.

~~~text
riemann target x [slices=8]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| target | Existing visual ID (plot) | Required |
| x | range, e.g. -2..4 | Required |
| slices | integer from 1 to 100 | 8 |

~~~lesson
video "Command reference"
scene demo
plot g "x**2"
riemann g 0..2 slices=6
~~~

![riemann example](previews/riemann.png)

### limit

Compare samples approaching a point from both sides.

~~~text
limit id expr [at=0.0]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| expr | text | Required |
| at | finite number | 0.0 |

~~~lesson
video "Command reference"
scene demo
limit l "(x**2-1)/(x-1)" at=1
~~~

![limit example](previews/limit.png)

### numberline

Place numeric values on a number line.

~~~text
numberline id values
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| values | comma-separated numbers | Required |

~~~lesson
video "Command reference"
scene demo
numberline n -2,0,1,3
~~~

![numberline example](previews/numberline.png)

### lintransform

Deform a Cartesian grid using a linear map.

~~~text
lintransform id values
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| values | matrix rows separated by ; | Required |

~~~lesson
video "Command reference"
scene demo
lintransform t "1,1;0,1"
~~~

![lintransform example](previews/lintransform.png)

### geometry

Draw points, a line, polygon, circle, or angle.

~~~text
geometry id points [shape=polygon]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| points | matrix rows separated by ; | Required |
| shape | points / line / polygon / circle / angle | polygon |

~~~lesson
video "Command reference"
scene demo
geometry g "0,0;3,0;1,2" shape=polygon
~~~

![geometry example](previews/geometry.png)

### graph

Draw edges between named nodes.

~~~text
graph id nodes edges
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| nodes | text | Required |
| edges | text | Required |

~~~lesson
video "Command reference"
scene demo
graph g "a|b|c|d" "a-b|b-c|b-d"
~~~

![graph example](previews/graph.png)

### dist

Show a histogram or normal density.

~~~text
dist id values [mode=hist] [bins=5]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| values | comma-separated numbers | Required |
| mode | hist / bell | hist |
| bins | integer from 1 to 100 | 5 |

~~~lesson
video "Command reference"
scene demo
dist h 1,1,2,3,5,5,5
~~~

![dist example](previews/dist.png)

### prob_tree

Compute the branches of two independent Bernoulli trials.

~~~text
prob_tree id p q
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| p | finite number | Required |
| q | finite number | Required |

~~~lesson
video "Command reference"
scene demo
prob_tree p 0.6 0.25
~~~

![prob_tree example](previews/prob_tree.png)

### diff

Show a line-by-line diff between two snippets.

~~~text
diff id before after
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| before | text | Required |
| after | text | Required |

~~~lesson
video "Command reference"
scene demo
diff d "x = 1" "x = 2"
~~~

![diff example](previews/diff.png)

### vars

Watch named values change across supplied frames.

~~~text
vars id text
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| text | text | Required |

~~~lesson
video "Command reference"
scene demo
vars v "count=0,total=0|count=1,total=3"
~~~

![vars example](previews/vars.png)

### stack

Show LIFO storage with optional push and pop operations.

~~~text
stack id values [ops=""]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| values | comma-separated numbers | Required |
| ops | text | "" |

~~~lesson
video "Command reference"
scene demo
stack s 1,2 ops="push:3|pop"
~~~

![stack example](previews/stack.png)

### queue

Show FIFO storage with optional enqueue and dequeue operations.

~~~text
queue id values [ops=""]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| values | comma-separated numbers | Required |
| ops | text | "" |

~~~lesson
video "Command reference"
scene demo
queue q 1,2 ops="enqueue:3|dequeue"
~~~

![queue example](previews/queue.png)

### linkedlist

Draw nodes in traversal order.

~~~text
linkedlist id text
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| text | text | Required |

~~~lesson
video "Command reference"
scene demo
linkedlist l "head|A|B|null"
~~~

![linkedlist example](previews/linkedlist.png)

### hashmap

Place keys in toy checksum buckets and show collisions.

~~~text
hashmap id keys [buckets=4]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| keys | text | Required |
| buckets | integer from 1 to 100 | 4 |

~~~lesson
video "Command reference"
scene demo
hashmap h "ant|cat|dog" buckets=4
~~~

![hashmap example](previews/hashmap.png)

### sort

Run insertion sort and show each insertion.

~~~text
sort id values
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| values | comma-separated numbers | Required |

~~~lesson
video "Command reference"
scene demo
sort s 8,2,4,1
~~~

![sort example](previews/sort.png)

### recursion

Trace factorial calls and return values.

~~~text
recursion id n
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| n | integer from 1 to 100 | Required |

~~~lesson
video "Command reference"
scene demo
recursion r 4
~~~

![recursion example](previews/recursion.png)

### bigo

Compare constant, logarithmic, linear and quadratic growth.

~~~text
bigo id [n=16]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| n | integer from 1 to 100 | 16 |

~~~lesson
video "Command reference"
scene demo
bigo b n=16
~~~

![bigo example](previews/bigo.png)

### backprop

Compute squared-error gradients in reverse layer order.

~~~text
backprop target inputs expected
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| target | Existing visual ID (neuralnet) | Required |
| inputs | comma-separated numbers | Required |
| expected | comma-separated numbers | Required |

~~~lesson
video "Command reference"
scene demo
neuralnet n 2,3,1
backprop n 0.5,1 1
~~~

![backprop example](previews/backprop.png)

### losscurve

Plot measured loss values in order.

~~~text
losscurve id values
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| values | comma-separated numbers | Required |

~~~lesson
video "Command reference"
scene demo
losscurve l 4,2,1,0.6,0.4
~~~

![losscurve example](previews/losscurve.png)

### embed

Draw labelled points from supplied two-dimensional embeddings.

~~~text
embed id text points [illustrative=False]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| text | text | Required |
| points | matrix rows separated by ; | Required |
| illustrative | true / false | False |

~~~lesson
video "Command reference"
scene demo
embed e "tea|coffee|car" "0,0;1,0.3;3,2" illustrative=true
~~~

![embed example](previews/embed.png)

### temperature

Compare softmax across temperatures.

~~~text
temperature id logits [temps=0.5..1..2]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| logits | comma-separated numbers | Required |
| temps | comma-separated numbers | (0.5, 1, 2) |

~~~lesson
video "Command reference"
scene demo
temperature t 3,2,0 temps=0.5,1,2
~~~

![temperature example](previews/temperature.png)

### transformer

Diagram a transformer block.

~~~text
transformer id
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |

~~~lesson
video "Command reference"
scene demo
transformer t
~~~

![transformer example](previews/transformer.png)

### convolve

Apply a sliding kernel with valid padding and unit stride.

~~~text
convolve id grid kernel
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| grid | matrix rows separated by ; | Required |
| kernel | matrix rows separated by ; | Required |

~~~lesson
video "Command reference"
scene demo
convolve c "1,2,3;4,5,6;7,8,9" "1,0;0,-1"
~~~

![convolve example](previews/convolve.png)

### decision_boundary

Classify points by the sign of a linear score.

~~~text
decision_boundary id points weights [illustrative=False]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| points | matrix rows separated by ; | Required |
| weights | comma-separated numbers | Required |
| illustrative | true / false | False |

~~~lesson
video "Command reference"
scene demo
decision_boundary d "0,0;2,1;1,3;-1,-1" 1,1,-2 illustrative=true
~~~

![decision_boundary example](previews/decision_boundary.png)

### kmeans

Run Lloyd's algorithm and show changing clusters.

~~~text
kmeans id points [k=2] [illustrative=False]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| points | matrix rows separated by ; | Required |
| k | integer from 1 to 100 | 2 |
| illustrative | true / false | False |

~~~lesson
video "Command reference"
scene demo
kmeans k "0,0;1,1;3,3;4,4" k=2 illustrative=true
~~~

![kmeans example](previews/kmeans.png)

### overfit

Compare a noisy interpolant with its synthetic data-generating curve.

~~~text
overfit id [seed=7]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| seed | integer from 1 to 100 | 7 |

~~~lesson
video "Command reference"
scene demo
overfit o
~~~

![overfit example](previews/overfit.png)

### confusion

Count true versus predicted labels and compute accuracy.

~~~text
confusion id truth pred
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| truth | comma-separated numbers | Required |
| pred | comma-separated numbers | Required |

~~~lesson
video "Command reference"
scene demo
confusion c 0,1,1,0 0,1,0,0
~~~

![confusion example](previews/confusion.png)

### diffusion

Show the forward diffusion formula on a small grid with seeded Gaussian noise.

~~~text
diffusion id values [steps=4] [seed=3]
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| values | matrix rows separated by ; | Required |
| steps | integer from 1 to 100 | 4 |
| seed | integer from 1 to 100 | 3 |

~~~lesson
video "Command reference"
scene demo
diffusion d "0,0,0;0,1,0;0,0,0" steps=4
~~~

![diffusion example](previews/diffusion.png)

### rag

Rank passages with token-overlap cosine and show retrieval feeding a prompt.

~~~text
rag id query passages
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| query | text | Required |
| passages | text | Required |

~~~lesson
video "Command reference"
scene demo
rag r "planet rings" "Saturn has rings|Mars is rocky|A planet orbits a star"
~~~

![rag example](previews/rag.png)

### agent_loop

Diagram a conceptual observe, decide, act, and check loop.

~~~text
agent_loop id
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |

~~~lesson
video "Command reference"
scene demo
agent_loop a
~~~

![agent_loop example](previews/agent_loop.png)

### gridworld

Find a shortest four-neighbour route through a grid.

~~~text
gridworld id grid
~~~

| Parameter | Type | Default |
| --- | --- | --- |
| id | ID | Required |
| grid | text | Required |

~~~lesson
video "Command reference"
scene demo
gridworld g "S.#.|..#.|...G"
~~~

![gridworld example](previews/gridworld.png)
