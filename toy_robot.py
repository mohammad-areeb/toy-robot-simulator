"""Toy Robot Simulator: my solution to the toy robot coding challenge.

I keep the robot's state as a tuple and every command is a plain function
that takes the old state and returns the new one.
"""

import argparse
import sys
from collections.abc import Iterable

TABLE_WIDTH = 5
TABLE_HEIGHT = 5

# I list these clockwise, so a right turn is the next item and a left turn the previous one.
DIRECTIONS = ["NORTH", "EAST", "SOUTH", "WEST"]

# How (x, y) changes for one MOVE. (0, 0) is the south-west corner,
# so NORTH is +y and EAST is +x.
STEPS = {"NORTH": (0, 1), "EAST": (1, 0), "SOUTH": (0, -1), "WEST": (-1, 0)}

COMMAND_HELP = (
    "Commands, one per line: PLACE X,Y,F (F is NORTH, EAST, SOUTH or WEST), "
    "MOVE, LEFT, RIGHT, REPORT."
)

# (x, y, facing), or None if the robot hasn't been placed yet.
RobotState = tuple[int, int, str] | None


# Robot rules

def is_on_table(x: int, y: int) -> bool:
    return 0 <= x < TABLE_WIDTH and 0 <= y < TABLE_HEIGHT


def place(robot: RobotState, x: int, y: int, facing: str) -> RobotState:
    # I ignore a placement off the table. If the robot was already
    # placed, it stays where it was.
    if not is_on_table(x, y):
        return robot
    return (x, y, facing)


def move(robot: RobotState) -> RobotState:
    if robot is None:
        return None
    x, y, facing = robot
    dx, dy = STEPS[facing]
    # I ignore a move that would take the robot off the table.
    if not is_on_table(x + dx, y + dy):
        return robot
    return (x + dx, y + dy, facing)


def turn(robot: RobotState, quarter_turns: int) -> RobotState:
    """Rotate on the spot: +1 is a right turn, -1 is a left turn."""
    if robot is None:
        return None
    x, y, facing = robot
    index = DIRECTIONS.index(facing)
    return (x, y, DIRECTIONS[(index + quarter_turns) % len(DIRECTIONS)])


def left(robot: RobotState) -> RobotState:
    return turn(robot, -1)


def right(robot: RobotState) -> RobotState:
    return turn(robot, 1)


def report(robot: RobotState) -> str | None:
    """The robot's position as "X,Y,F", or None if it isn't on the table."""
    if robot is None:
        return None
    x, y, facing = robot
    return f"{x},{y},{facing}"


# Reading commands

def parse_command(line: str) -> tuple[str, tuple]:
    """Split a line such as "PLACE 0,0,NORTH" into ("PLACE", (0, 0, "NORTH")).

    Raises ValueError if the line isn't a valid command.
    """
    words = line.split(maxsplit=1)
    if not words:
        raise ValueError("empty command")
    command = words[0].upper()
    argument = words[1] if len(words) > 1 else ""

    if command == "PLACE":
        return command, parse_place_argument(argument)
    if command not in ("MOVE", "LEFT", "RIGHT", "REPORT"):
        raise ValueError(f"unknown command '{words[0]}'")
    if argument:
        raise ValueError(f"{command} doesn't take anything after it")
    return command, ()


def parse_place_argument(text: str) -> tuple[int, int, str]:
    """Turn "X,Y,F" into (x, y, facing). Spaces around the commas are allowed."""
    parts = [part.strip() for part in text.split(",")]
    if len(parts) != 3:
        raise ValueError("PLACE needs X,Y,F, for example PLACE 0,0,NORTH")
    x_text, y_text, facing = parts[0], parts[1], parts[2].upper()

    try:
        x, y = int(x_text), int(y_text)
    except ValueError:
        raise ValueError("X and Y must be whole numbers") from None

    if facing not in DIRECTIONS:
        raise ValueError("F must be NORTH, EAST, SOUTH or WEST")

    return x, y, facing


def execute(robot: RobotState, command: str, arguments: tuple) -> tuple[RobotState, str | None]:
    """Apply one parsed command. Returns the new state and any text to print."""
    if command == "PLACE":
        return place(robot, *arguments), None
    if command == "MOVE":
        return move(robot), None
    if command == "LEFT":
        return left(robot), None
    if command == "RIGHT":
        return right(robot), None
    if command == "REPORT":
        return robot, report(robot)
    # parse_command only lets known commands through, so reaching here would mean a bug in my code.
    raise ValueError(f"no handler for command '{command}'")


# Running the program

def run(lines: Iterable[str]) -> None:
    """Run each line in turn, starting with the robot off the table.

    REPORT output goes to stdout. Lines that can't be understood are skipped
    with a message on stderr, so stdout only ever holds the robot's reports.
    """
    robot = None
    for line_number, line in enumerate(lines, start=1):
        if not line.strip():
            continue  # blank lines are fine
        try:
            command, arguments = parse_command(line)
        except ValueError as error:
            print(f"Ignoring line {line_number}: {error}", file=sys.stderr)
            continue
        robot, output = execute(robot, command, arguments)
        if output is not None:
            print(output)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="python toy_robot.py",
        description="Simulate a toy robot moving on a 5x5 table.",
        epilog=COMMAND_HELP,
    )
    parser.add_argument(
        "file", nargs="?", help="file of commands (default: read from standard input)"
    )
    args = parser.parse_args(argv)

    if args.file is None:
        # I only show the hint to a person typing, not when input is piped in.
        if sys.stdin.isatty():
            print(COMMAND_HELP, file=sys.stderr)
            print("Press Ctrl-D (Ctrl-Z then Enter on Windows) to finish.", file=sys.stderr)
        run(sys.stdin)
        return

    try:
        commands = open(args.file, encoding="utf-8")
    except OSError as error:
        sys.exit(f"Can't read '{args.file}': {error.strerror}")
    with commands:
        run(commands)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)  # the usual exit code for Ctrl-C, without a traceback
