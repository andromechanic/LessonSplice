"""Manim rendering backend."""

from pathlib import Path
from tempfile import TemporaryDirectory
from textwrap import fill

from .layout import THEMES, Stage, event_seconds, frame_count
from .model import ScriptError
from .validate import compile_movie


def check_installation(directory):
    import av
    from manim import MathTypst, Text, tempconfig

    with tempconfig({"media_dir": directory}):
        Text("Chalkcast", font="sans-serif")
        MathTypst("frac(1, 2)")
    av.Codec("libx264", "w")


def setup_clip(directory):
    from manim import Create, MathTypst, Scene, tempconfig

    class SanityClip(Scene):
        def construct(self):
            self.play(Create(MathTypst("frac(1, 2) + frac(1, 2) = 1")), run_time=1)
            self.wait(1)

    with tempconfig({"media_dir": str(directory), "quality": "low_quality", "output_file": "setup"}):
        SanityClip().render()


QUALITIES = {"draft": (480, 15), "hd": (1080, 30), "4k": (2160, 30)}


def configuration(movie, quality, directory, output):
    stage = Stage.for_size(movie.size)
    resolution, fps = QUALITIES[quality]
    long_edge = round(resolution * 16 / 9 / 2) * 2
    dimensions = {"16:9": (long_edge, resolution), "9:16": (resolution, long_edge),
                  "1:1": (resolution, resolution)}[movie.size]
    return {
        "media_dir": str(directory), "video_dir": str(directory),
        "output_file": str(output), "frame_width": stage.width,
        "frame_height": stage.height, "pixel_width": dimensions[0], "pixel_height": dimensions[1],
        "frame_rate": fps, "background_color": THEMES[movie.theme].background,
        "disable_caching": True, "verbosity": "ERROR", "progress_bar": "none",
    }


def fit(mob, bounds, padding=.03):
    factor = min(1, (bounds.width - padding) / max(.001, mob.width),
                 (bounds.height - padding) / max(.001, mob.height))
    return mob.scale(factor).move_to(bounds.center)


def srt_time(seconds):
    milliseconds = round(seconds * 1000)
    minutes, rest = divmod(milliseconds, 60_000)
    hours, minutes = divmod(minutes, 60)
    seconds, milliseconds = divmod(rest, 1000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds:03d}"


def write_captions(path, captions):
    path.write_text("\n\n".join(
        f"{i}\n{srt_time(start)} --> {srt_time(end)}\n{text}"
        for i, (start, end, text) in enumerate(captions, 1)
    ) + ("\n" if captions else ""), encoding="utf-8")


def build_scene(movie, plans, fps, captions, keyframes):
    from manim import FadeIn, FadeOut, Scene, Text, VGroup

    from .characters import CHARACTERS
    from .render_cast import Rig, perform

    stage = Stage.for_size(movie.size)
    palette = THEMES[movie.theme]

    class ChalkcastScene(Scene):
        def construct(self):
            self.clock = 0
            for plan in plans:
                self.clear()
                self.actors = {}
                self.actor_states = {}
                self.visuals = {}
                self.slots = {}
                self.caption = None
                self.add(fit(Text(movie.title, color=palette.text, font_size=38,
                                  weight="BOLD"), stage.header))
                for key, obj in plan.initial.items():
                    self.insert(key, obj.visual, obj.slot)
                self.reflow()
                if not plan.beats:
                    self.wait_frames(frame_count(.75, fps))
                for beat in plan.beats:
                    self.play_beat(beat)

        def insert(self, key, visual, slot):
            from .render_visuals import make_visual
            self.visuals[key] = make_visual(visual, palette)
            self.slots[key] = slot
            self.add(self.visuals[key])

        def reflow(self):
            for key, bounds in stage.positions(list(self.slots.items())).items():
                mob = self.visuals[key]
                if not hasattr(mob, "intrinsic_size"):
                    mob.intrinsic_size = (mob.width, mob.height)
                width, height = mob.intrinsic_size
                if width and mob.width:
                    mob.scale(width / mob.width)
                fit(mob, bounds)

        def wait_frames(self, frames):
            self.wait(frames / fps)
            self.clock += frames

        def play_beat(self, beat):
            seconds = max(event_seconds(event) for event in beat)
            frames = frame_count(seconds, fps)
            seconds = frames / fps
            speaking, actions, lines, animations = {}, {}, [], []
            for event in beat:
                kind, data = event.visual.kind, event.visual.data
                if kind == "say":
                    actor = data["actor"]
                    if actor:
                        speaking[actor] = data["mood"]
                        self.actor_states[actor] = (data["mood"], True)
                    lines.append(f"{actor.title()}: {data['text']}" if actor else data["text"])
                elif kind == "action":
                    actor, action = data["actor"], data["action"]
                    mood, visible = self.actor_states.get(actor, ("neutral", True))
                    if action in {"enter", "show", "exit", "hide"}:
                        visible = action in {"enter", "show"}
                    self.actor_states[actor] = (mood, visible)
                    actions[actor] = data
                elif kind != "wait":
                    self.visual_action(event, animations, seconds)
            self.reflow()
            actor_names = [actor for actor, (_, visible) in self.actor_states.items() if visible]
            for name, rig in self.actors.items():
                if name not in actor_names and name in actions and actions[name]["action"] == "exit":
                    animations.append(FadeOut(rig, run_time=min(seconds, .45)))
                else:
                    self.remove(rig)
            self.actors = {}
            for index, name in enumerate(actor_names):
                mood = self.actor_states[name][0]
                action = actions.get(name, {})
                target = self.visuals.get(action.get("target")) or (
                    next(reversed(self.visuals.values())) if self.visuals else None
                )
                bounds = stage.actor_position(index, len(actor_names))
                gaze = 0 if target is None else max(-1, min(1, (target.get_x() - bounds.x) / 2))
                rig = fit(Rig(CHARACTERS[name], mood, gaze, action.get("action", "")), bounds)
                self.actors[name] = rig
                self.add(rig)
                animations.append(perform(rig, seconds, name in speaking, action.get("action", "")))
            if self.caption is not None:
                self.remove(self.caption)
                self.caption = None
            if lines:
                text = "\n".join(lines)
                captions.append((self.clock / fps, (self.clock + frames) / fps, text))
                if movie.captions:
                    chars = max(23, int(stage.width * 7))
                    self.caption = fit(Text("\n".join(fill(line, chars) for line in lines),
                                            color=palette.text, font_size=30), stage.captions)
                    self.add(self.caption)
            if animations:
                self.play(*animations, run_time=seconds)
                self.clock += frames
            else:
                self.wait_frames(frames)
            keyframes.append(max(0, self.clock - max(1, fps // 6)))

        def visual_action(self, event, animations, seconds):
            from .render_visuals import animate_visual
            animate_visual(self, event, animations, seconds, palette)

    return ChalkcastScene()


def render(movie, output, *, quality="hd", scene=None, **options):
    """Render to MP4 and write a sibling SRT."""
    from manim import tempconfig

    plans, issues = compile_movie(movie)
    if issues:
        raise ScriptError(issues)
    if scene is not None:
        plans = [plan for plan in plans if plan.name == scene]
        if not plans:
            raise ValueError(f"unknown scene '{scene}'")
    output = Path(output).resolve()
    if output.suffix.lower() != ".mp4":
        raise ValueError("use an .mp4 output path")
    output.parent.mkdir(parents=True, exist_ok=True)
    subtitles, frames = [], []
    with TemporaryDirectory(dir=output.parent) as directory:
        target = Path(directory) / "video.mp4"
        with tempconfig(configuration(movie, quality, directory, target)):
            build_scene(movie, plans, QUALITIES[quality][1], subtitles, frames).render()
        target.replace(output)
    write_captions(output.with_suffix(".srt"), subtitles)
    return output


def preview(movie, output):
    """Render a draft and sample it into a contact sheet."""
    import av
    from PIL import Image, ImageOps

    output = Path(output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as directory:
        video = render(movie, Path(directory) / "preview.mp4", quality="draft")
        with av.open(str(video)) as container:
            stream = container.streams.video[0]
            count = stream.frames or 1
            picks = {min(count - 1, int(count * (i + .75) / 8)) for i in range(8)}
            thumbs = [ImageOps.contain(frame.to_image(), (340, 300))
                      for i, frame in enumerate(container.decode(stream)) if i in picks]
        if not thumbs:
            raise ValueError("preview has no frames")
        width, height = thumbs[0].size
        columns = 2 if width > height else 4
        columns = min(columns, len(thumbs))
        rows = (len(thumbs) + columns - 1) // columns
        sheet = Image.new("RGB", ((width + 8) * columns + 8, (height + 8) * rows + 8),
                          THEMES[movie.theme].background)
        for index, thumb in enumerate(thumbs):
            sheet.paste(thumb, (8 + (index % columns) * (width + 8),
                                8 + (index // columns) * (height + 8)))
        sheet.save(output)
    return output
