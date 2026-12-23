from itertools import combinations, product

from chalkcast.layout import Stage, event_seconds, frame_count, reading_time
from chalkcast.render import srt_time


def test_zones_and_slots_do_not_intersect():
    for size in ("16:9", "9:16", "1:1"):
        stage = Stage.for_size(size)
        zones = (stage.header, stage.content, stage.actors, stage.captions)
        assert all(not a.overlaps(b) for a, b in combinations(zones, 2))
        for slots in product((None, "left", "right", "top", "center"), repeat=4):
            rects = stage.positions(list(enumerate(slots)))
            assert len(rects) == len(slots)
            assert all(not a.overlaps(b) for a, b in combinations(rects.values(), 2))
            for rect in rects.values():
                assert abs(rect.x) + rect.width / 2 <= stage.width / 2
                assert abs(rect.y) + rect.height / 2 <= stage.height / 2


def test_caption_timing():
    assert reading_time("The longer sentence takes longer to read.") > reading_time("Hi!")
    assert frame_count(1.01, 15) == 16
    assert srt_time(3599.9996) == "01:00:00,000"
