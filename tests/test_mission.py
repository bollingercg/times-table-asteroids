import random

import pytest

from mission import Mission, make_problem


def test_problem_uses_a_chosen_table():
    rng = random.Random(1)
    for _ in range(200):
        p = make_problem([7], rng)
        assert 7 in (p.a, p.b)
        assert p.answer == p.a * p.b
        assert 1 <= p.a <= 12 and 1 <= p.b <= 12


def test_problem_text_uses_times_sign():
    rng = random.Random(2)
    p = make_problem([3], rng)
    assert p.text == f"{p.a} × {p.b}"


def test_problem_avoids_answers_already_on_screen():
    rng = random.Random(3)
    on_screen = {6 * b for b in range(1, 12)}  # leaves only 6 x 12 = 72
    for _ in range(50):
        p = make_problem([6], rng, avoid=on_screen)
        assert p.answer == 72


def test_problem_falls_back_when_every_answer_is_taken():
    rng = random.Random(4)
    on_screen = {2 * b for b in range(1, 13)}
    p = make_problem([2], rng, avoid=on_screen)
    assert p.answer in on_screen


def test_mission_needs_at_least_one_table():
    with pytest.raises(ValueError):
        Mission([])


def test_hit_scores_and_builds_streak():
    m = Mission([5], rng=random.Random(0))
    p = m.next_problem()
    m.hit(p)
    m.hit(m.next_problem())
    assert m.streak == 2
    assert m.score == 10 + 20  # streak bonus: 10 points times streak
    assert m.correct == 2


def test_speed_rises_every_three_in_a_row_and_is_capped():
    m = Mission([5], rng=random.Random(0))
    start = m.speed
    for _ in range(3):
        m.hit(m.next_problem())
    assert m.speed > start
    for _ in range(300):
        m.hit(m.next_problem())
    assert m.speed == Mission.MAX_SPEED


def test_miss_resets_streak_slows_down_and_records_fact():
    m = Mission([8], rng=random.Random(0))
    for _ in range(6):
        m.hit(m.next_problem())
    fast = m.speed
    p = m.next_problem()
    m.miss(p)
    assert m.streak == 0
    assert m.speed < fast
    assert p in m.to_practice


def test_speed_never_drops_below_start():
    m = Mission([8], rng=random.Random(0))
    for _ in range(5):
        m.miss(m.next_problem())
    assert m.speed == Mission.START_SPEED


def test_mission_ends_after_its_asteroid_count():
    m = Mission([4], rng=random.Random(0), length=3)
    problems = [m.next_problem() for _ in range(3)]
    assert m.next_problem() is None
    assert not m.over
    m.hit(problems[0])
    m.miss(problems[1])
    assert not m.over
    m.hit(problems[2])
    assert m.over


def test_practice_list_has_no_duplicates():
    m = Mission([9], rng=random.Random(0))
    p = make_problem([9], random.Random(5))
    m.miss(p)
    m.miss(p)
    assert m.to_practice.count(p) == 1
