import wave

import av

from chalkcast.render import render
from chalkcast.script import parse


def test_audio_timing_scene_cache_and_mux(tmp_path):
    recording = tmp_path / "clip.wav"
    with wave.open(str(recording), "wb") as stream:
        stream.setparams((1, 2, 8000, 0, "NONE", "not compressed"))
        stream.writeframes(bytes(32000))
    text = """video "Sound" size=1:1 captions=false
scene a
> Short caption. audio=clip.wav
scene b
> Second line.
"""
    movie = parse(text, tmp_path)
    output = tmp_path / "out.mp4"
    render(movie, output, quality="draft")
    clips = {p.name: p.stat().st_mtime_ns for p in (tmp_path / ".chalkcast-cache").glob("*.mp4")}
    assert len(clips) == 2
    changed = parse(text.replace("Second line.", "Revised line."), tmp_path)
    render(changed, output, quality="draft")
    all_clips = {p.name: p.stat().st_mtime_ns for p in (tmp_path / ".chalkcast-cache").glob("*.mp4")}
    assert len(all_clips) == 3
    assert all(all_clips[key] == value for key, value in clips.items())
    assert "00:00:00,000 --> 00:00:02,200" in output.with_suffix(".srt").read_text()
    with av.open(str(output)) as media:
        assert len(media.streams.audio) == 1
        codec = media.streams.video[0].codec_context
        assert codec.width == codec.height == 480
