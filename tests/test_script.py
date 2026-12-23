from dataclasses import replace

import pytest

from chalkcast import Video
from chalkcast.model import ScriptError
from chalkcast.script import parse


def test_shared_model():
    parsed = parse('video "Lesson"\ncast pip nova\nscene hook\npip [curious]: Hello.\n& nova.wave')
    video = Video("Lesson")
    pip, nova = video.cast("pip", "nova")
    with video.scene("hook"):
        pip.say("Hello.", mood="curious")
        nova.wave(parallel=True)
    assert video.model.characters == parsed.characters
    assert video.model.scenes[0].cues == [replace(cue, line=0) for cue in parsed.scenes[0].cues]


def test_errors_are_aggregated():
    with pytest.raises(ScriptError) as error:
        parse('video "X"\ncast pipp\nscene hook\n& pip.wave\nplto g 1\nnova [bogus]: Hi.')
    assert [item.line for item in error.value.issues] == [2, 4, 5, 6]
    assert "Did you mean 'pip'?" in str(error.value)
