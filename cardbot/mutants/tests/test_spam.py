from __future__ import annotations

from cardbot.spam import SpamGuard, fingerprint, is_rude


def test_fifth_identical_note_is_flagged_and_earlier_ones_are_not():
    guard = SpamGuard()

    results = [guard.is_duplicate(10, "одна и та же заметка", now=0) for _ in range(4)]
    fifth = guard.is_duplicate(10, "одна и та же заметка", now=0)

    assert results == [False, False, False, False]
    assert fifth is True


def test_case_and_spaces_do_not_make_a_new_note():
    guard = SpamGuard(limit=2)

    guard.is_duplicate(10, "Заметка  про  лид", now=0)

    assert guard.is_duplicate(10, "  заметка про лид ", now=1) is True


def test_different_notes_of_the_same_user_are_not_duplicates():
    guard = SpamGuard(limit=2)

    for i in range(5):
        assert guard.is_duplicate(10, f"заметка номер {i}", now=i) is False


def test_duplicates_of_other_users_do_not_count():
    guard = SpamGuard(limit=2)

    guard.is_duplicate(10, "текст", now=0)
    guard.is_duplicate(20, "текст", now=0)

    assert guard.is_duplicate(10, "текст", now=1) is True
    assert guard.is_duplicate(20, "текст", now=1) is True


def test_old_repeats_fall_out_of_the_window():
    guard = SpamGuard(limit=3, window=60)

    for _ in range(2):
        guard.is_duplicate(10, "текст", now=0)

    assert guard.is_duplicate(10, "текст", now=61) is False


def test_rude_words_are_detected_as_whole_words_only():
    assert is_rude("ну ты и дурак") is True
    assert is_rude("ДУРАЦКИЙ день") is False
    assert is_rude("обычная заметка про лиды") is False


def test_check_prefers_duplicate_and_returns_reason():
    guard = SpamGuard(limit=2)

    assert guard.check(10, "привет", now=0) is None
    assert guard.check(10, "привет", now=1) == "duplicate"
    assert guard.check(11, "ты дурак", now=1) == "rude"


def test_fingerprint_ignores_case_and_extra_spaces():
    assert fingerprint("  Одна   Заметка ") == "одна заметка"
