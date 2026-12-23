# LessonSplice for script-writing models

Write a small .lesson file. Run lessonsplice validate FILE, fix every reported line, run lessonsplice preview FILE, then lessonsplice render FILE -q draft. Use -q hd for delivery. Render one scene with --scene NAME. List commands or ask lessonsplice help COMMAND only when needed.

## Grammar

Start video "Title" [size=16:9|9:16|1:1] [theme=chalk|paper|neon] [math=typst|latex]. Optional cast lists actor IDs. A scene ID starts clean. Add keep=a,b to inherit visual IDs from the previous scene. One cue per line, indentation optional. # starts a comment at the start of a line.

Set narration=auto on the video or render with --narrate to generate speech and assign cast voices automatically. Use voice ACTOR "Installed name" only to override an assignment.

Speech is actor [mood]: Words. Omit the mood for neutral. > Words narrates. actor.action [target] gestures. Actors enter automatically. & before a cue makes it share the previous beat. Add dur=3 for seconds. Quoted arguments may contain spaces and equals signs. @left, @right, @top or @center places a visual. For a multiline argument, put <<< last on the command line and >>> alone after the content. For a recording, end a speech line with audio="local.wav".

Use fresh visual IDs and define references before using them. Use | for labelled items, , for numbers, ; between matrix rows, -2..4 for ranges. Quote multiword text. Default timing gives speech about 2.8 words a second. Keep each scene to six visuals. Write .lesson instead of Python, rely on defaults, call help only for an unfamiliar command, and edit only failing lines. Aim for 600 tokens per minute.

Use commas for every numeric list, including option values such as temps=0.5,1,2, sizes and layers, and code line numbers such as lines=1,3. Use two dots only for an interval with exactly two endpoints, such as x=-2..4.

## Actors

nova robot, pip student, sage owl, byte programmer, glitch gremlin, tensor cube, grad hiker, dot tokens. Moods neutral happy excited curious confused surprised sad worried angry proud sleepy determined.

Actions enter exit move jump spin wave nod shake point look think celebrate facepalm shrug grow shrink hide show hold. Use help ACTOR for signature actions.

## Math and accuracy

Typst math takes no dollar delimiters. Use frac(a, b), sqrt(x), x^2, w_(i), sum_(i=0)^n and multi-letter labels in double quotes. For inner quotes, use a single-quoted outer .lesson argument. LaTeX backslash commands need math=latex and a local TeX installation. For plot use arithmetic in x, powers with ** and functions like sin(x). Set the range with x=-1..7. Code is displayed. run highlights line numbers starting at one. Mark invented numeric data as illustrative in a caption or through the command's illustrative option.

## Command signatures

Square brackets mark optional parameters. Visual declarations start with a new ID. Use lessonsplice help COMMAND for a worked example.

~~~text
video title [size=16:9] [theme=chalk] [math=typst] [captions=True] [music=""] [narration=off]
cast characters
scene name [keep=""]
voice character voice
say text [actor=""] [mood=neutral] [audio=""]
action actor action [target=""]
title id text
text id text
bullets id text
callout id text [tone=note]
arrow id start end
box id text
table id text
flowchart id text
highlight target
morph source target
zoom target
clear [target=all]
wait seconds
eq id text
step id text
plot id expr [x=-5..5] [xlabel=x] [ylabel=y]
vector id values
matrix id values
matmul id a b
code id text [lang=python]
run target [lines=""]
terminal id text
array id values
tree id text
bsearch id values target
neuralnet id sizes
forward target inputs
descend target [start=0.0] [lr=0.2] [steps=8]
tokens id text
attend id text [queries=""] [keys=""] [illustrative=False]
softmax id logits [temp=1.0]
image id file
compare id left right
timeline id text
focus target
transition [style=fade]
sfx file [volume=0.7]
tangent target [at=0.0]
area target x
riemann target x [slices=8]
limit id expr [at=0.0]
numberline id values
lintransform id values
geometry id points [shape=polygon]
graph id nodes edges
dist id values [mode=hist] [bins=5]
prob_tree id p q
diff id before after
vars id text
stack id values [ops=""]
queue id values [ops=""]
linkedlist id text
hashmap id keys [buckets=4]
sort id values
recursion id n
bigo id [n=16]
backprop target inputs expected
losscurve id values
embed id text points [illustrative=False]
temperature id logits [temps=0.5..1..2]
transformer id
convolve id grid kernel
decision_boundary id points weights [illustrative=False]
kmeans id points [k=2] [illustrative=False]
overfit id [seed=7]
confusion id truth pred
diffusion id values [steps=4] [seed=3]
rag id query passages
agent_loop id
gridworld id grid
~~~

## Complete examples

~~~lesson
video "The square rule"
cast pip sage
scene proof
  eq e "x^2"
  pip: What is the slope at two?
  plot g "x**2" x=-1..4
  tangent g at=2
  & sage.point g
  sage: The slope is twice x, so here it is four.
~~~

~~~lesson
video "Pick a sorted half" size=9:16
cast byte
scene search
  bsearch b 2,5,8,13,21 13
  byte: Every comparison leaves a smaller sorted range.
~~~

~~~lesson
video "Where the weight goes"
cast nova
scene scores
  softmax s 2,1,0
  nova: Convert each illustrative score into a share of the total.
  & nova.point s
~~~
