"""Manim rendering backend."""

from pathlib import Path
from tempfile import TemporaryDirectory
from textwrap import fill

from .layout import THEMES, Stage, event_seconds, frame_count
from .model import Cue, ScriptError
from .validate import Event, compile_movie


def check_installation(directory):
    import av
    from manim import MathTypst, Text, tempconfig

    with tempconfig({"media_dir": directory}):
        Text("LessonSplice", font="sans-serif")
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


def fit(mob, bounds, padding=.03, max_scale=1):
    factor = min(max_scale, (bounds.width - padding) / max(.001, mob.width),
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


def build_scene(movie, plans, fps, timings):
    from manim import FadeIn, FadeOut, Line, Scene, Text, Wait
    import numpy as np

    from .characters import CHARACTERS
    from .render_cast import Rig, perform

    stage = Stage.for_size(movie.size)
    palette = THEMES[movie.theme]

    class LessonSpliceScene(Scene):
        def construct(self):
            from .render_visuals import animate_visual

            for plan in plans:
                self.clear()
                self.actors = {}
                self.actor_states = {}
                self.visuals = {}
                self.slots = {}
                self.caption = None
                self.add(fit(Text(movie.title, font="sans-serif", color=palette.text, font_size=38,
                                  weight="BOLD"), stage.header))
                edge = stage.header.width / 2
                self.add(Line((-edge, 2.92, 0), (edge, 2.92, 0),
                              color=palette.accent, stroke_width=1.4, stroke_opacity=.45))
                for key, obj in plan.initial.items():
                    self.insert(key, obj.visual, obj.slot, settled=True)
                self.reflow()
                for obj in plan.initial.values():
                    for effect in obj.effects:
                        animate_visual(self, Event(Cue(effect.kind), effect), [], 1, palette, settled=True)
                if not plan.beats:
                    self.wait(frame_count(.75, fps) / fps)
                for beat in plan.beats:
                    self.play_beat(beat)

        def insert(self, key, visual, slot, *, settled=False):
            from .render_visuals import make_visual
            self.visuals[key] = make_visual(visual, palette, settled=settled)
            self.slots[key] = slot
            self.add(self.visuals[key])

        def reflow(self):
            for key, bounds in stage.positions(list(self.slots.items())).items():
                mob = self.visuals[key]
                if getattr(mob, "lessonsplice_bounds", None) == bounds:
                    continue
                mob.lessonsplice_bounds = bounds
                if not hasattr(mob, "intrinsic_size"):
                    mob.intrinsic_size = (mob.width, mob.height)
                width, height = mob.intrinsic_size
                if width and mob.width:
                    mob.scale(width / mob.width)
                fit(mob, bounds, max_scale=1.65)

        def content_rect(self, key):
            return stage.positions(list(self.slots.items()))[key]

        def play_beat(self, beat):
            frames = max(timings[id(event)] for event in beat)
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
                elif kind not in {"wait", "sfx"}:
                    self.visual_action(event, animations, seconds)
            self.reflow()
            actor_names = [actor for actor, (_, visible) in self.actor_states.items() if visible]
            for name in actor_names.copy():
                gesture = actions.get(name, {})
                if gesture.get("action") == "move":
                    actor_names.remove(name)
                    target = gesture.get("target")
                    if target == "left" or target in self.visuals and self.visuals[target].get_x() < 0:
                        actor_names.insert(0, name)
                    else:
                        actor_names.append(name)
            self.actor_states = {
                **{name: self.actor_states[name] for name in actor_names},
                **{name: state for name, state in self.actor_states.items() if not state[1]},
            }
            previous = dict(self.actors)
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
                dest = np.asarray(bounds.center)
                if action.get("action") == "move" and name in previous:
                    rig.move_to(previous[name].get_center())
                if name not in previous and name not in speaking and action.get("action") in {"enter", "show"}:
                    animations.append(FadeIn(rig))
                else:
                    animations.append(perform(rig, seconds, name in speaking, action.get("action", ""), dest))
            if self.caption is not None:
                self.remove(self.caption)
                self.caption = None
            if lines:
                if movie.captions:
                    chars = max(23, int(stage.width * 7))
                    self.caption = fit(Text("\n".join(fill(line, chars) for line in lines),
                                            font="sans-serif", color=palette.text, font_size=30), stage.captions)
                    self.add(self.caption)
            if animations:
                self.play(*animations, Wait(seconds))
            else:
                self.wait(seconds)

        def visual_action(self, event, animations, seconds):
            from .render_visuals import animate_visual
            animate_visual(self, event, animations, seconds, palette)

    return LessonSpliceScene()


def assigned_voice(movie, actor):
    from .characters import CHARACTERS

    return movie.voices.get(actor) or (CHARACTERS[actor].voice if actor else "")


def unrecorded_speech(plans):
    for plan in plans:
        for beat in plan.beats:
            for event in beat:
                if event.visual.kind == "say" and not event.visual.data["audio"]:
                    yield event.visual.data


def schedule(movie, plans, fps, directory, narrator, *, voices=None):
    from .audio import decode, duration

    voices = voices or {}
    timings, subtitles, frames, recordings = {}, [], [], []
    clock = 0
    for plan in plans:
        if not plan.beats:
            clock += frame_count(.75, fps)
        for beat in plan.beats:
            lines = []
            for event in beat:
                data, kind = event.visual.data, event.visual.kind
                path = None
                if kind == "say":
                    actor = data["actor"]
                    text = data["text"]
                    lines.append(f"{actor.title()}: {text}" if actor else text)
                    path = data["audio"]
                    if not path and narrator is not None:
                        voice = assigned_voice(movie, actor) or voices.get(actor, "")
                        path = narrator.synthesize(text, voice,
                                                   Path(directory) / f"voice-{len(recordings)}.wav")
                elif kind == "sfx":
                    path = data["file"]
                samples = decode(path) if path else None
                length = duration(samples) if samples is not None else 0
                if samples is not None:
                    recordings.append((clock / fps, samples, data.get("volume", 1.0)))
                timings[id(event)] = frame_count(event_seconds(event, length), fps)
            end = clock + max(timings[id(event)] for event in beat)
            if lines:
                subtitles.append((clock / fps, end / fps, "\n".join(lines)))
            frames.append(max(clock, end - max(1, fps // 6)))
            clock = end
    return timings, subtitles, frames, recordings, clock / fps


def render(movie, output, *, quality="hd", scene=None, keyframes=None, narrate=None,
           narrator=None, cache=True):
    """Render to MP4 and write a sibling SRT."""
    from manim import tempconfig
    from .audio import OfflineNarrator, decode, mix
    from .media import combine, scene_key
    from .validate import AUDIO, asset

    plans, issues = compile_movie(movie)
    if issues:
        raise ScriptError(issues)
    all_plans = plans
    if scene is not None:
        plans = [plan for plan in plans if plan.name == scene]
        if not plans:
            raise ValueError(f"unknown scene '{scene}'")
    output = Path(output).resolve()
    if output.suffix.lower() != ".mp4":
        raise ValueError("use an .mp4 output path")
    output.parent.mkdir(parents=True, exist_ok=True)
    narrate = movie.narration == "auto" if narrate is None else narrate
    voices = {}
    if narrate and narrator is None and next(unrecorded_speech(plans), None) is not None:
        narrator = OfflineNarrator()
        actors = dict.fromkeys(data["actor"] for data in unrecorded_speech(all_plans)
                               if data["actor"] and not assigned_voice(movie, data["actor"]))
        voices = narrator.assign(actors)
    fps = QUALITIES[quality][1]
    with TemporaryDirectory(dir=output.parent) as directory:
        timings, subtitles, frames, recordings, seconds = schedule(
            movie, plans, fps, directory, narrator, voices=voices)
        clips = []
        cache_root = output.parent / ".lessonsplice-cache"
        if cache:
            cache_root.mkdir(exist_ok=True)
        for index, plan in enumerate(plans):
            target = Path(directory, f"scene-{index}.mp4")
            cached = cache_root / f"{scene_key(movie, plan, quality, timings)}.mp4" if cache else target
            if not cached.is_file() or cached.stat().st_size == 0:
                with tempconfig(configuration(movie, quality, directory, target)):
                    build_scene(movie, [plan], fps, timings).render()
                if cache:
                    target.replace(cached)
            clips.append(cached)
        music = decode(asset(movie.root, movie.music, AUDIO)) if movie.music else None
        samples = mix(recordings, music, seconds) if recordings or music is not None else None
        target = Path(directory) / "video.mp4"
        combine(clips, target, samples)
        target.replace(output)
    write_captions(output.with_suffix(".srt"), subtitles)
    if keyframes is not None:
        keyframes.extend(frames)
    return output


def preview(movie, output):
    """Render a draft and sample it into a contact sheet."""
    import av
    from PIL import Image, ImageOps

    output = Path(output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as directory:
        frames = []
        video = render(movie, Path(directory) / "preview.mp4", quality="draft",
                       keyframes=frames, cache=False, narrate=False)
        with av.open(str(video)) as container:
            stream = container.streams.video[0]
            count = stream.frames or 1
            if len(frames) > 8:
                frames = [frames[round(i * (len(frames) - 1) / 7)] for i in range(8)]
            picks = {min(count - 1, i) for i in frames} or {0}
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


def character_sheet(output):
    from manim import Rectangle, Scene, Text, VGroup, tempconfig

    from .characters import CHARACTERS, MOODS
    from .layout import Rect
    from .render_cast import Rig

    palette = THEMES["chalk"]
    characters = tuple(CHARACTERS.values())
    output = Path(output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    columns = len(MOODS)
    width, height = 2.05 + columns * 1.4, 1.9 + len(characters) * 1.23

    class Sheet(Scene):
        def construct(self):
            def label(text, x, y, size, color):
                self.add(Text(text, font="sans-serif", font_size=size, color=color).move_to((x, y, 0)))

            label("LessonSplice cast", -width / 2 + 2.2, height / 2 - .42, 31, palette.text)
            for column, mood in enumerate(MOODS):
                x = -width / 2 + 2.2 + column * 1.4
                label(mood.capitalize(), x, height / 2 - 1.03, 17, palette.muted)
                for row, character in enumerate(characters):
                    y = height / 2 - 1.8 - row * 1.23
                    tile = Rectangle(width=1.34, height=1.16, stroke_width=0,
                                     fill_color=palette.panel, fill_opacity=.72).move_to((x, y, 0))
                    self.add(tile, fit(Rig(character, mood), Rect(x, y, 1.05, .97)))
                    if column == 0:
                        label(character.name.title(), -width / 2 + .74, y, 21, palette.text)
            self.wait(1)

    with TemporaryDirectory(dir=output.parent) as directory:
        temporary = Path(directory) / output.name
        options = {"media_dir": directory, "images_dir": directory, "output_file": str(temporary),
                   "frame_width": width, "frame_height": height, "pixel_width": round(width * 136),
                   "pixel_height": round(height * 136), "save_last_frame": True, "write_to_movie": False,
                   "background_color": palette.background, "progress_bar": "none", "verbosity": "ERROR"}
        with tempconfig(options):
            Sheet().render()
        temporary.replace(output)
    return output
