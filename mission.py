"""Game rules for Times Table Asteroids, kept free of pygame so they can be tested.

A Mission hands out a fixed number of multiplication problems (one per asteroid),
scores the ones answered in time, and remembers the ones that got away so the
player can see which facts to practice.
"""

import random
from dataclasses import dataclass


@dataclass(frozen=True)
class Problem:
    a: int
    b: int

    @property
    def answer(self):
        return self.a * self.b

    @property
    def text(self):
        return f"{self.a} × {self.b}"


def make_problem(tables, rng, avoid=()):
    """Pick a fact from one of `tables`, preferring answers not in `avoid`.

    Avoiding answers already on screen means a typed number always points at
    exactly one asteroid. If every answer is taken, any fact will do.
    """
    facts = [(t, n) for t in tables for n in range(1, 13)]
    fresh = [f for f in facts if f[0] * f[1] not in avoid]
    table, n = rng.choice(fresh or facts)
    # Show the chosen table on either side so 7 × 3 and 3 × 7 both appear.
    return Problem(table, n) if rng.random() < 0.5 else Problem(n, table)


class Mission:
    START_SPEED = 30  # pixels per second an asteroid falls
    SPEED_STEP = 8
    MAX_SPEED = 110
    STREAK_PER_STEP = 3  # correct answers in a row before asteroids speed up

    def __init__(self, tables, rng=None, length=20):
        if not tables:
            raise ValueError("Pick at least one times table")
        self.tables = sorted(tables)
        self.rng = rng or random.Random()
        self.length = length
        self.issued = 0
        self.resolved = 0
        self.score = 0
        self.streak = 0
        self.best_streak = 0
        self.correct = 0
        self.speed = self.START_SPEED
        self.to_practice = []

    def next_problem(self, avoid=()):
        """The next asteroid's problem, or None once the mission has issued them all."""
        if self.issued >= self.length:
            return None
        self.issued += 1
        return make_problem(self.tables, self.rng, avoid)

    def hit(self, problem):
        self.resolved += 1
        self.correct += 1
        self.streak += 1
        self.best_streak = max(self.best_streak, self.streak)
        self.score += 10 * self.streak
        if self.streak % self.STREAK_PER_STEP == 0:
            self.speed = min(self.MAX_SPEED, self.speed + self.SPEED_STEP)

    def miss(self, problem):
        """An asteroid got past: ease off one speed step and note the fact."""
        self.resolved += 1
        self.streak = 0
        self.speed = max(self.START_SPEED, self.speed - self.SPEED_STEP)
        if problem not in self.to_practice:
            self.to_practice.append(problem)

    @property
    def over(self):
        return self.resolved >= self.length
