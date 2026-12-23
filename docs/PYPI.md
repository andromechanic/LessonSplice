# LessonSplice

![A LessonSplice lesson script on the left and its rendered gradient descent plot, Pip and Nova on the right](https://github.com/andromechanic/LessonSplice/raw/refs/heads/main/docs/assets/lessonsplice-hero.png)

**Turn a short script into an animated lesson.** LessonSplice brings together mathematical notation, computed diagrams, syntax-highlighted code, and an original cast of eight animated characters. Write a `.lesson` file in a text editor or build the same lesson in Python. The renderer produces an MP4 and an SRT subtitle file.

[Quick start](https://github.com/andromechanic/LessonSplice#quick-start) · [Example videos](https://github.com/andromechanic/LessonSplice#example-videos) · [Python API](https://github.com/andromechanic/LessonSplice#python-api) · [Manual](https://github.com/andromechanic/LessonSplice/blob/main/docs/MANUAL.md) · [Credits](https://github.com/andromechanic/LessonSplice#credits)

## Quick start

Use Python 3.11 or newer, preferably in a virtual environment. If your system needs Cairo or Pango development libraries, follow the [platform installation guide](https://github.com/andromechanic/LessonSplice/blob/main/docs/MANUAL.md#install).

~~~shell
python -m pip install lessonsplice
lessonsplice doctor
lessonsplice new downhill
~~~

Replace `downhill.lesson` with this example.

~~~lesson
video "A walk downhill"
cast pip nova

scene loss
  pip [curious]: How does a model improve a guess?
  plot curve "(x-3)**2" x=-1..7 xlabel=weight ylabel=loss
  nova: Take a step in the direction that lowers the loss.
  descend curve start=-0.5 lr=0.2 steps=8
  & nova.point curve
~~~

~~~shell
lessonsplice validate downhill.lesson
lessonsplice preview downhill.lesson
lessonsplice render downhill.lesson -q hd
~~~

Preview creates a PNG contact sheet. Render creates `downhill.mp4` and `downhill.srt`. Add `--narrate` or set `narration=auto` on the video header to generate speech with installed offline voices. Windows uses its system voices. On macOS and Linux install `lessonsplice[voice]` and follow the [narration setup](https://github.com/andromechanic/LessonSplice/blob/main/docs/MANUAL.md#themes-ratios-captions-and-sound).

## Example videos

| Lesson | What it shows | Source | Watch |
| --- | --- | --- | --- |
| How Gradient Descent Works | Real update steps on a loss curve | [.lesson](https://github.com/andromechanic/LessonSplice/blob/main/examples/gradient_descent.lesson) | [MP4](https://github.com/andromechanic/LessonSplice/blob/main/examples/gradient_descent.mp4) |
| Binary Search | The search interval narrowing, followed by a code walkthrough | [.lesson](https://github.com/andromechanic/LessonSplice/blob/main/examples/binary_search.lesson) | [MP4](https://github.com/andromechanic/LessonSplice/blob/main/examples/binary_search.mp4) |
| What Attention Does | Computed attention weights from illustrative token vectors | [.lesson](https://github.com/andromechanic/LessonSplice/blob/main/examples/attention.lesson) | [MP4](https://github.com/andromechanic/LessonSplice/blob/main/examples/attention.mp4) |

## What you can make

- **Math lessons** with Typst equations, derivations, function plots, matrix operations, and geometry diagrams.
- **Code walkthroughs** with Pygments highlighting, line-by-line cues, and traced algorithms such as sorting and binary search.
- **AI explainers** with gradient descent, neural networks, softmax, attention, and other computed visuals.
- **Videos with character dialogue** using [eight original vector characters](https://github.com/andromechanic/LessonSplice/blob/main/docs/characters.png), automatic captions, optional offline speech, and your own recordings or music.

Choose 16:9, 9:16, or 1:1 and a dark, light, or neon theme. LessonSplice fits scenes to the frame and caches unchanged scenes when you rerender. Use `lessonsplice list commands` or `lessonsplice help plot` to discover syntax.

## Python API

The Python API builds the same scenes as the script language.

~~~python
from lessonsplice import Video

lesson = Video("A walk downhill")
pip, nova = lesson.cast("pip", "nova")

with lesson.scene("loss"):
    pip.say("How does a model improve a guess?", mood="curious")
    lesson.plot("curve", "(x-3)**2", x=(-1, 7), xlabel="weight", ylabel="loss")
    nova.say("Take a step in the direction that lowers the loss.")
    lesson.descend("curve", start=-0.5, lr=0.2, steps=8)

lesson.render("lesson.mp4", quality="hd")
~~~

## Documentation and development

- [Manual](https://github.com/andromechanic/LessonSplice/blob/main/docs/MANUAL.md) for installation, tutorials, and an illustrated command reference.
- [AI manual](https://github.com/andromechanic/LessonSplice/blob/main/docs/AI_MANUAL.md) for compact script-writing instructions.
- [Contributing](https://github.com/andromechanic/LessonSplice/blob/main/CONTRIBUTING.md) for setup, tests, and the package layout.
- [Changelog](https://github.com/andromechanic/LessonSplice/blob/main/CHANGELOG.md) and [release checklist](https://github.com/andromechanic/LessonSplice/blob/main/docs/RELEASING.md) for maintainers.

## Credits

Thank you to **Grant Sanderson (3Blue1Brown)** for creating the original Manim and showing how animation can make the reasoning behind mathematics visible. LessonSplice grew from that idea. Thanks to the **Manim Community developers** for maintaining the rendering engine LessonSplice uses. [3Blue1Brown](https://www.3blue1brown.com/about/) · [Original Manim](https://github.com/3b1b/manim) · [Manim Community](https://github.com/ManimCommunity/manim)

LessonSplice is an independent project with its own cast and lessons. [Full credits and acknowledgments](https://github.com/andromechanic/LessonSplice/blob/main/ACKNOWLEDGMENTS.md)

## License

LessonSplice is available under the [MIT License](https://github.com/andromechanic/LessonSplice/blob/main/LICENSE). Dependencies retain their own licenses.
