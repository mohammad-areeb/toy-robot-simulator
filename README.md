# Toy Robot Simulator

My solution to the Toy Robot coding challenge. A toy robot moves around a 5x5
table without falling off. My program reads commands and prints the robot's
position whenever it gets a `REPORT`.

## Requirements

Python 3.10 or newer. The program uses only the standard library. The tests need pytest.

## Running it

From the repository root:

```bash
# Run the commands in a file
python toy_robot.py test_data/example_c.txt

# Pipe commands in
cat test_data/example_a.txt | python toy_robot.py

# Or type commands yourself (Ctrl-D to finish, Ctrl-Z then Enter on Windows)
python toy_robot.py
```

Example:

```
$ python toy_robot.py test_data/example_c.txt
3,3,NORTH
```

## Commands

One command per line:

| Command | What it does |
|---|---|
| `PLACE X,Y,F` | Puts the robot at X,Y facing F (`NORTH`, `EAST`, `SOUTH` or `WEST`). (0,0) is the south-west corner. |
| `MOVE` | Moves one square forward. |
| `LEFT` / `RIGHT` | Turns 90 degrees without moving. |
| `REPORT` | Prints the position as `X,Y,F`. |

The rules:

- Commands before the first valid `PLACE` are ignored.
- A `PLACE` or `MOVE` that would put the robot off the table is ignored, and the robot carries on taking commands.
- `PLACE` can be used again at any time to move the robot somewhere else.

## How I handle input

- I only write `REPORT` output to standard output, so it can be piped or compared directly.
- A line that isn't a valid command (a typo, `PLACE 1,2`, `PLACE 1,1,UP`, `MOVE 2`) is skipped, and I print a message with the line number to standard error:
  ```
  Ignoring line 4: F must be NORTH, EAST, SOUTH or WEST
  ```
- Commands are not case sensitive, and spaces around the commas are allowed (`place 1, 2, north` works). Blank lines are skipped.
- The exit code is 0 after a normal run, even if some lines were skipped, and 1 if the input file can't be read.

## Design choices

- **Plain functions with the state as a tuple.** The robot is either `None` (not placed yet) or `(x, y, facing)`. Each command is a function that takes the current state and returns a new one, so nothing is mutated and each rule can be tested on its own.
- **Directions in clockwise order.** I keep `NORTH, EAST, SOUTH, WEST` in a list, so turning right is the next item and turning left is the previous one, wrapping round with `%`. That avoids a separate lookup table for each turn.
- **Parsing is separate from the rules.** `parse_command` turns a line into a command and its arguments, or raises `ValueError` with a readable message. The rule functions never see bad input.
- **Being lenient about input, strict about output.** I accept lower case and extra spaces because those are easy mistakes to make when typing, but I reject anything ambiguous (such as `MOVE 2`) instead of guessing what was meant.
- **The table size is held in constants** (`TABLE_WIDTH`, `TABLE_HEIGHT`), so a different size is a one-line change.

## Running the tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

`tests/test_acceptance.py` runs the program exactly as a user would, on every
file in `test_data/`, and checks the output matches. It also checks piped input
and the exit code for a missing file.

GitHub Actions runs the tests on Python 3.10, 3.12 and 3.14 on every push (`.github/workflows/tests.yml`).

## Test data

Each `test_data/NAME.txt` holds commands, and `test_data/NAME.expected` holds the exact output they should give.

| File | What it checks |
|---|---|
| `example_a`, `example_b`, `example_c` | The three examples from the brief |
| `commands_before_place` | MOVE, LEFT, RIGHT and REPORT are ignored until the robot is placed |
| `never_placed` | No output at all if no PLACE is ever valid |
| `place_off_table` | Off-table placements are ignored, and don't move a robot that's already placed |
| `place_again` | A second PLACE moves the robot |
| `walk_the_edges` | Drives into all four edges and carries on after each blocked move |
| `turning` | Four LEFTs and four RIGHTs bring the robot back to where it started |
| `messy_input` | Invalid lines are skipped, and lower case and extra spaces are accepted |

To add a test case, I just add a new `.txt` and `.expected` pair. The acceptance tests pick it up automatically.
