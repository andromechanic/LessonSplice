# Chalkcast Video

![A Chalkcast lesson script on the left and its rendered gradient descent plot, Pip and Nova on the right](https://github.com/andromechanic/Chalkcast/raw/refs/heads/main/docs/assets/chalkcast-hero.png)

**Turn a short script into an animated lesson.** Chalkcast brings together mathematical notation, computed diagrams, syntax-highlighted code, and an original cast of eight animated characters. Write a `.chalk` file in a text editor or build the same lesson in Python. The renderer produces an MP4 and an SRT subtitle file.

[Quick start](https://github.com/andromechanic/Chalkcast#quick-start) · [Example videos](https://github.com/andromechanic/Chalkcast#example-videos) · [Python API](https://github.com/andromechanic/Chalkcast#python-api) · [Manual](https://github.com/andromechanic/Chalkcast/blob/main/docs/MANUAL.md) · [Credits](https://github.com/andromechanic/Chalkcast#credits)

## Quick start

Use Python 3.11 or newer, preferably in a virtual environment. If your system needs Cairo or Pango development libraries, follow the [platform installation guide](https://github.com/andromechanic/Chalkcast/blob/main/docs/MANUAL.md#install).

~~~shell
python -m pip install chalkcast-video
chalkcast doctor
chalkcast new lesson
~~~

Replace `lesson.chalk` with this example.

~~~chalk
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
chalkcast validate lesson.chalk
chalkcast preview lesson.chalk
chalkcast render lesson.chalk -q hd
~~~

Preview creates a PNG contact sheet. Render creates `lesson.mp4` and `lesson.srt`. Add `--narrate` or set `narration=auto` on the video header to generate speech with installed offline voices. Windows uses its system voices. On macOS and Linux install `chalkcast-video[voice]` and follow the [narration setup](https://github.com/andromechanic/Chalkcast/blob/main/docs/MANUAL.md#themes-ratios-captions-and-sound).

## Example videos

| Lesson | What it shows | Source | Watch |
| --- | --- | --- | --- |
| How Gradient Descent Works | Real update steps on a loss curve | [.chalk](https://github.com/andromechanic/Chalkcast/blob/main/examples/gradient_descent.chalk) | [MP4](https://github.com/andromechanic/Chalkcast/blob/main/examples/gradient_descent.mp4) |
| Binary Search | The search interval narrowing, followed by a code walkthrough | [.chalk](https://github.com/andromechanic/Chalkcast/blob/main/examples/binary_search.chalk) | [MP4](https://github.com/andromechanic/Chalkcast/blob/main/examples/binary_search.mp4) |
| What Attention Does | Computed attention weights from illustrative token vectors | [.chalk](https://github.com/andromechanic/Chalkcast/blob/main/examples/attention.chalk) | [MP4](https://github.com/andromechanic/Chalkcast/blob/main/examples/attention.mp4) |

## What you can make

- **Math lessons** with Typst equations, derivations, function plots, matrix operations, and geometry diagrams.
- **Code walkthroughs** with Pygments highlighting, line-by-line cues, and traced algorithms such as sorting and binary search.
- **AI explainers** with gradient descent, neural networks, softmax, attention, and other computed visuals.
- **Videos with character dialogue** using [eight original vector characters](https://github.com/andromechanic/Chalkcast/blob/main/docs/characters.png), automatic captions, optional offline speech, and your own recordings or music.

Choose 16:9, 9:16, or 1:1 and a dark, light, or neon theme. Chalkcast fits scenes to the frame and caches unchanged scenes when you rerender. Use `chalkcast list commands` or `chalkcast help plot` to discover syntax.

## Python API

The package name on PyPI is `chalkcast-video`. Import it as `chalkcast`.

~~~python
from chalkcast import Video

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

- [Manual](https://github.com/andromechanic/Chalkcast/blob/main/docs/MANUAL.md) for installation, tutorials, and an illustrated command reference.
- [AI manual](https://github.com/andromechanic/Chalkcast/blob/main/docs/AI_MANUAL.md) for compact script-writing instructions.
- [Contributing](https://github.com/andromechanic/Chalkcast/blob/main/CONTRIBUTING.md) for setup, tests, and the package layout.
- [Changelog](https://github.com/andromechanic/Chalkcast/blob/main/CHANGELOG.md) and [release checklist](https://github.com/andromechanic/Chalkcast/blob/main/docs/RELEASING.md) for maintainers.

## Credits

Thank you to **Grant Sanderson (3Blue1Brown)** for creating the original Manim and showing how animation can make the reasoning behind mathematics visible. Chalkcast grew from that idea. Thanks to the **Manim Community developers** for maintaining the rendering engine Chalkcast uses. [3Blue1Brown](https://www.3blue1brown.com/about/) · [Original Manim](https://github.com/3b1b/manim) · [Manim Community](https://github.com/ManimCommunity/manim)

Chalkcast is an independent project with its own cast and lessons. [Full credits and acknowledgments](https://github.com/andromechanic/Chalkcast/blob/main/ACKNOWLEDGMENTS.md)

## License

Chalkcast is available under the [MIT License](https://github.com/andromechanic/Chalkcast/blob/main/LICENSE). Dependencies retain their own licenses.
