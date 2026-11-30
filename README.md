# Times Table Asteroids

A times-tables practice game for 4th graders. Asteroids carrying multiplication
problems drift toward the ship; type the answer and press Enter to blast one.

- **Pick tables** on the start screen (any mix of 1 to 12).
- **Gentle pace:** asteroids start slow and speed up every 3 correct answers in a
  row. A miss slows them back down and shows the right answer. No game over.
- **Missions** are 20 asteroids. The summary lists facts to practice.

## Run

```bash
./run.sh
```

## Test

```bash
.venv/bin/pytest
```

Game rules live in `mission.py` (no pygame, fully tested); `game.py` draws the
screens and reads the keyboard.
