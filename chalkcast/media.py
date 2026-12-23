"""Scene cache keys and MP4 assembly."""

from fractions import Fraction
from functools import lru_cache
import hashlib
import heapq
import importlib.metadata
import json
from pathlib import Path


@lru_cache(maxsize=1)
def renderer_revision():
    directory = Path(__file__).parent
    files = [*directory.glob("render*.py"), directory / "layout.py", directory / "characters.py"]
    digest = hashlib.sha256()
    for file in sorted(files):
        digest.update(file.read_bytes())
    for package in ("manim", "typst", "Pygments"):
        digest.update(importlib.metadata.version(package).encode())
    return digest.hexdigest()


def scene_key(movie, plan, quality, timings):
    from dataclasses import asdict
    from .characters import CHARACTERS

    files = {}
    cast = {}

    def visual_data(visual):
        if visual.kind == "image":
            path = Path(visual.data["file"])
            if path not in files:
                with path.open("rb") as stream:
                    files[path] = hashlib.file_digest(stream, "sha256").hexdigest()
            return {**visual.data, "file": files[path]}
        if visual.kind in ("say", "action") and visual.data["actor"]:
            name = visual.data["actor"]
            cast[name] = asdict(CHARACTERS[name])
        return visual.data

    data = {
        "revision": renderer_revision(),
        "movie": (movie.title, movie.size, movie.theme, movie.captions, quality),
        "initial": [(key, obj.slot, obj.visual.kind, visual_data(obj.visual),
                     [(effect.kind, visual_data(effect)) for effect in obj.effects])
                    for key, obj in plan.initial.items()],
        "beats": [[(event.visual.kind, visual_data(event.visual), event.cue.slot,
                    timings[id(event)]) for event in beat] for beat in plan.beats],
        "cast": cast,
    }
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def combine(clips, output, samples=None):
    """Remux encoded video without re-encoding and optionally encode an AAC mix."""
    import av

    from .audio import RATE

    with av.open(str(clips[0])) as first, av.open(str(output), "w") as target:
        video = target.add_stream_from_template(first.streams.video[0])
        audio = None
        if samples is not None:
            audio = target.add_stream("aac", rate=RATE)
            audio.codec_context.layout = "stereo"
            audio.codec_context.bit_rate = 128_000

        def video_packets():
            elapsed = Fraction(0)
            for clip in clips:
                with av.open(str(clip)) as reader:
                    stream = reader.streams.video[0]
                    offset = round(elapsed / stream.time_base)
                    span = 0
                    for packet in reader.demux(stream):
                        if packet.dts is None:
                            continue
                        span = max(span, packet.pts + packet.duration)
                        packet.dts += offset
                        packet.pts += offset
                        timestamp = packet.dts * packet.time_base
                        packet.stream = video
                        yield timestamp, packet
                    elapsed += span * stream.time_base

        def audio_packets():
            for start in range(0, samples.shape[1], 1024):
                frame = av.AudioFrame.from_ndarray(samples[:, start:start+1024].copy(),
                                                   format="fltp", layout="stereo")
                frame.sample_rate = RATE
                frame.time_base = Fraction(1, RATE)
                frame.pts = start
                for packet in audio.encode(frame):
                    yield packet.dts * packet.time_base, packet
            for packet in audio.encode(None):
                yield packet.dts * packet.time_base, packet

        packets = (heapq.merge(video_packets(), audio_packets(), key=lambda pair: pair[0])
                   if audio is not None else video_packets())
        for _, packet in packets:
            target.mux(packet)
