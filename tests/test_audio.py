import wave

import av

from lessonsplice import audio
from lessonsplice.cli import main
from lessonsplice.render import render
from lessonsplice.script import parse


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
    clips = {p.name: p.stat().st_mtime_ns for p in (tmp_path / ".lessonsplice-cache").glob("*.mp4")}
    assert len(clips) == 2
    changed = parse(text.replace("Second line.", "Revised line."), tmp_path)
    render(changed, output, quality="draft")
    all_clips = {p.name: p.stat().st_mtime_ns for p in (tmp_path / ".lessonsplice-cache").glob("*.mp4")}
    assert len(all_clips) == 3
    assert all(all_clips[key] == value for key, value in clips.items())
    assert "00:00:00,000 --> 00:00:02,200" in output.with_suffix(".srt").read_text()
    with av.open(str(output)) as media:
        assert len(media.streams.audio) == 1
        codec = media.streams.video[0].codec_context
        assert codec.width == codec.height == 480


def test_voice_pool_stays_in_default_language():
    voices = [("system", [b"\x05en-US"]), ("second", ["en_GB"]), ("french", ["fr"])]
    assert audio.same_language_voices("system", voices) == ("system", "second")


def test_automatic_voices_are_muxed_and_follow_render_options(tmp_path, monkeypatch):
    calls = []

    class TestNarrator(audio.OfflineNarrator):
        def __init__(self):
            self._windows = True

        def _windows_voices(self):
            return "first", [("first", ["en-US"]), ("second", ["en-GB"])]

        def synthesize(self, text, voice, output):
            calls.append((text, voice))
            with wave.open(str(output), "wb") as stream:
                stream.setparams((1, 2, 8000, 0, "NONE", "not compressed"))
                stream.writeframes(bytes(6400))
            return output

    monkeypatch.setattr(audio, "OfflineNarrator", TestNarrator)
    script = tmp_path / "lesson.lesson"
    script.write_text(
        'video "Sound" narration=auto\ncast pip nova sage\nvoice sage "My voice"\n'
        'scene first\npip: Hello!\nscene second\nnova: Hello!\nsage: Welcome!\n',
        encoding="utf-8",
    )
    output = tmp_path / "video.mp4"
    args = ["render", str(script), "--scene", "second", "-q", "draft", "-o", str(output)]
    assert main(args) == 0
    assert calls == [("Hello!", audio.VoiceProfile("second", 0)), ("Welcome!", "My voice")]
    with av.open(str(output)) as media:
        assert len(media.streams.audio) == 1
    assert "00:00:00,000 --> 00:00:00,600" in output.with_suffix(".srt").read_text()

    calls.clear()
    assert main([*args, "--no-narrate"]) == 0
    assert not calls
    with av.open(str(output)) as media:
        assert not media.streams.audio
