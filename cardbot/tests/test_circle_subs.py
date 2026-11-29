from __future__ import annotations

import re

from cardbot.circle.subs import Cue, Word, ass_color, ass_time, cue_line, make_cues, to_ass


def words(*pairs: tuple[str, float]) -> list[Word]:
    return [Word(text, start, start + 0.4) for text, start in pairs]


def test_three_words_per_cue_max():
    cues = make_cues(words(*[(f"слово{i}", i * 0.5) for i in range(9)]))
    assert all(len(cue.words) <= 3 for cue in cues)
    assert sum(len(cue.words) for cue in cues) == 9


def test_cues_do_not_overlap_and_grow_monotonically():
    cues = make_cues(words(*[(f"слово{i}", i * 0.22) for i in range(20)]))
    for current, following in zip(cues, cues[1:], strict=False):
        assert current.start <= following.start
        assert current.end <= following.start + 0.011
    assert all(cue.end > cue.start for cue in cues)


def test_sentence_end_flushes_cue():
    cues = make_cues(
        [
            Word("привет.", 0.0, 0.3),
            Word("это", 0.4, 0.6),
            Word("тест", 0.6, 0.9),
        ]
    )
    assert [cue.text for cue in cues] == ["привет.", "это тест"]


def test_empty_words_are_dropped():
    cues = make_cues([Word("   ", 0.0, 0.2), Word("ок", 0.3, 0.6)])
    assert len(cues) == 1
    assert cues[0].text == "ок"


def test_ass_time_format():
    assert ass_time(0) == "0:00:00.00"
    assert ass_time(61.5) == "0:01:01.50"
    assert ass_time(3600 + 2.25) == "1:00:02.25"


def test_ass_color_is_bbggrr():
    assert ass_color((182, 255, 60)) == "&H003CFFB6"
    assert ass_color((255, 255, 255)) == "&H00FFFFFF"


def test_ass_file_has_karaoke_for_every_word():
    cues = make_cues(words(("раз", 0.0), ("два", 0.5), ("три", 1.0)))
    content = to_ass(cues)
    assert content.count("Dialogue:") == 1
    assert content.count("\\k") == 3
    assert "PlayResX: 640" in content
    assert "PlayResY: 640" in content
    assert "Style: Caption,Inter" in content


def test_ass_escapes_braces_from_transcript():
    cue = Cue(0.0, 1.0, (Word("{\\an8}злой", 0.0, 1.0),))
    content = to_ass([cue])
    dialogue = content.splitlines()[-1]
    assert "{\\an" not in dialogue
    assert "ЗЛОЙ" in dialogue


def test_cue_line_centisecond_timings():
    cue = Cue(0.0, 1.2, (Word("раз", 0.0, 0.5), Word("два", 0.5, 1.2)))
    line = cue_line(cue)
    assert re.search(r"\{\\k50\}РАЗ", line)
    assert re.search(r"\{\\k70\}ДВА", line)


def test_uppercase_can_be_disabled():
    cue = Cue(0.0, 1.0, (Word("Привет", 0.0, 1.0),))
    assert "Привет" in cue_line(cue, uppercase=False)


def test_long_span_is_split():
    cue_words = [Word(f"w{i}", i * 1.5, i * 1.5 + 1.2) for i in range(5)]
    cues = make_cues(cue_words)
    assert all(cue.end - cue.start <= 3.2 for cue in cues)
