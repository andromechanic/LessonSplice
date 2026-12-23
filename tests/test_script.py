import pytest

from lessonsplice import Video
from lessonsplice.cli import main
from lessonsplice.model import ScriptError
from lessonsplice.script import load, parse
from lessonsplice.validate import compile_movie


def test_shared_model():
    parsed = parse('video "Lesson"\ncast pip nova\nscene hook\npip [curious]: Hello.\n& nova.wave')
    video = Video("Lesson")
    pip, nova = video.cast("pip", "nova")
    with video.scene("hook"):
        pip.say("Hello.", mood="curious")
        nova.wave(parallel=True)
    assert video.model == parsed


def test_new_script_extension_and_existing_paths(tmp_path):
    stem = tmp_path / "demo"
    assert main(["new", str(stem)]) == 0
    script = stem.with_suffix(".lesson")
    existing = stem.with_suffix(".chalk")
    existing.write_bytes(script.read_bytes())
    assert load(existing) == load(script)


def test_errors_are_aggregated():
    with pytest.raises(ScriptError) as error:
        parse('video "X"\ncast pipp\nscene hook\n& pip.wave\nplto g 1\nnova [bogus]: Hi.')
    assert [item.line for item in error.value.issues] == [2, 4, 5, 6]
    assert "Did you mean 'pip'?" in str(error.value)


def test_keep_multiline_and_required_project_paths(tmp_path):
    movie = parse("""video "Example"
scene first
code sample lang=python <<<
    def x():
        return 1
>>>
scene second keep=sample
run sample lines=1,2
""", tmp_path)
    assert movie.scenes[0].cues[0].args["text"] == "def x():\n    return 1"
    with pytest.raises(ScriptError, match="project-relative"):
        parse('video "Example"\nscene a\nimage x "https://example.test/a.png"', tmp_path)
    with pytest.raises(ScriptError, match="unsupported Typst math function"):
        parse('video "Example"\nscene a\neq x \'read("file.txt")\'', tmp_path)


def test_multiline_dialogue():
    movie = parse('video "Example"\nscene a\npip: <<<\n  Line one.\n  Line two.\n>>>\n> <<<\n  Narration.\n>>>')
    assert [cue.args["text"] for cue in movie.scenes[0].cues] == ["Line one.\nLine two.", "Narration."]


def test_keep_retains_visual_effect_data():
    movie = parse('video "Example"\nscene a\nplot g "x**2"\ntangent g at=2\nscene b keep=g\nwait 1')
    scenes, issues = compile_movie(movie)
    assert not issues
    assert scenes[1].initial["g"].effects[0].data["slope"] > 3.999
