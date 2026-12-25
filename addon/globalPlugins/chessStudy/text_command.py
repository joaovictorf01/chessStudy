# coding: utf-8
# pyright: basic

# This file is covered by the GNU General Public License.
# See the file COPYING.txt for more details.

"""What is typed in the text mode that is not a move: "p N", "s e", "b e4", "l", "h".

Free of NVDA imports. The commands and their letters are the ones of Lichess's
blind mode (`ui/round/src/view/nvuiView.ts`, `ui/lib/src/nvui/command.ts`); m, d,
a and draw are this add-on's. As there, the first word decides: no command is a
legal move ("b e4" has a space, "b4" does not), and a slash in front is accepted.
What a board has besides that (v in the puzzles, e in the analysis) comes in `extra`.
"""

import dataclasses
import typing as t

from .board_picture import clock_text
from .game_tree import MOVE_MARK_SYMBOLS
from .i18n import _
from .notation import render_file, render_square
from .paths import import_bundled
from .position_text import PIECE_ORDER, piece_on_square
from .spoken_messages import spoken_piece_group_name, spoken_piece_name


with import_bundled():
	import chess


ATTACKERS = "attackers"
BOARD = "board"
HELP = "help"
LAST = "last"
MATERIAL = "material"
PIECES = "pieces"
POSITION = "position"
SCAN = "scan"

# The commands every board has.
_WORDS = {
	"a": ATTACKERS,
	"b": BOARD,
	"board": BOARD,
	"d": POSITION,
	"h": HELP,
	"help": HELP,
	"l": LAST,
	"last": LAST,
	"m": MATERIAL,
	"p": PIECES,
	"s": SCAN,
}

# The ones only some boards have; see the functions at the end.
CLOCK = "clock"
COMMENT = "comment"
DRAW = "draw"
EVALUATE = "evaluate"
FORWARD = "forward"
GOAL = "goal"
HINT = "hint"
LEAVE_VARIATION = "leave variation"
NEXT = "next"
OPENING = "opening"
BACK = "back"
RESTART = "restart"
REVEAL = "reveal"
REVIEW_MOVE = "review move"
TAKE_BACK = "take back"
THREAT = "threat"
VARIATIONS = "variations"
VERDICT = "verdict"


@dataclasses.dataclass(frozen=True)
class ExtraCommand:
	"""A command of some boards only: the same letter may be another thing on another board."""

	name: str
	words: tuple[str, ...]
	help: str


@dataclasses.dataclass(frozen=True)
class TextCommand:
	name: str
	argument: str = ""


def read_command(text: str, extra: t.Iterable[ExtraCommand] = ()) -> t.Optional[TextCommand]:
	"""The command typed, or None when the text is to be read as a move.

	`extra` are the commands of this board that not every board has.
	"""
	word, _space, argument = text.strip().removeprefix("/").partition(" ")
	word = word.lower()
	name = _WORDS.get(word) or next((command.name for command in extra if word in command.words), None)
	return None if name is None else TextCommand(name, argument.strip())


def read_square(argument: str) -> t.Optional[chess.Square]:
	try:
		return chess.parse_square(argument.lower())
	except ValueError:
		return None


def square_problem(argument: str) -> str:
	# Translators: Answer in the text mode when a command that needs a square, such as "b e4", got something else; {text} is what was typed.
	return _("{text} is not a square. Type it as e4.").format(text=argument or "?")


def square_text(board: chess.Board, square: chess.Square, style: str) -> str:
	"""What stands on a square: the answer to "b e4"."""
	name = render_square(chess.square_name(square), style)
	piece = board.piece_at(square)
	if piece is None:
		# Translators: Answer to the command "b e4" in the text mode when nothing stands there; {square} is the square.
		return _("{square} empty").format(square=name)
	return piece_on_square(name, piece)


def pieces_text(board: chess.Board, argument: str, style: str) -> str:
	"""Where the pieces of a kind are: "p N" the white knights, "p n" the black ones, "p A" and "p a" all."""
	letter = argument.lower()
	if len(argument) != 1 or letter not in "apnbrqk":
		# Translators: Answer in the text mode when the command p was not followed by a piece letter. The letters are typed as shown, in every language.
		return _(
			"Type p and a piece letter: p N for the white knights, p n for the black ones, p A or p a for all.",
		)
	color = chess.WHITE if argument.isupper() else chess.BLACK
	types = PIECE_ORDER if letter == "a" else (chess.Piece.from_symbol(letter).piece_type,)
	groups = []
	for piece_type in types:
		squares = board.pieces(piece_type, color)
		if squares:
			names = ", ".join(render_square(chess.square_name(square), style) for square in squares)
			# Translators: One line of the pieces in the position as text, e.g. "Rooks: a1, f1".
			name = spoken_piece_group_name(piece_type, len(squares))
			groups.append(_("{piece}: {squares}").format(piece=name, squares=names))
		elif letter != "a":
			# Translators: Answer to "p q" in the text mode when that side has no such piece, e.g. "queen: none"; it follows the name of the side.
			groups.append(_("{piece}: none").format(piece=spoken_piece_name(piece_type)))
	pieces = "; ".join(groups)
	if color == chess.WHITE:
		# Translators: Answer to "p N" in the text mode, e.g. "White, knights: b1, g1".
		return _("White, {pieces}").format(pieces=pieces)
	# Translators: Answer to "p n" in the text mode, e.g. "Black, knights: b8, g8".
	return _("Black, {pieces}").format(pieces=pieces)


def scan_text(board: chess.Board, argument: str, style: str, from_black: bool = False) -> str:
	"""The pieces on a file or a rank, "s e" or "s 4", from the player's side of the board."""
	line = argument.lower()
	if len(line) != 1 or line not in "abcdefgh12345678":
		# Translators: Answer in the text mode when the command s was not followed by a file or a rank.
		return _("Type s and a file or a rank: s e, s 4.")
	squares = [square for square in chess.SQUARES if line in chess.square_name(square)]
	if from_black:
		squares.reverse()
	occupied = [
		piece_on_square(render_square(chess.square_name(square), style), piece)
		for square in squares
		if (piece := board.piece_at(square)) is not None
	]
	if occupied:
		return ", ".join(occupied)
	if line.isdigit():
		# Translators: A rank with no pieces in the rank by rank description; {rank} is its number.
		return _("Rank {rank}: empty.").format(rank=line)
	# Translators: Answer to the command "s e" in the text mode when the file has no pieces; {file} is its letter.
	return _("File {file}: empty.").format(file=render_file(line, style))


def clocks_text(sides: t.Iterable[tuple[str, float]]) -> str:
	"""Both clocks, "You: 4:58, Computer: 5:00"; `sides` has each side's name and seconds, the player's first."""
	return ", ".join(f"{name}: {clock_text(seconds)}" for name, seconds in sides)


def help_lines(extra: t.Iterable[ExtraCommand] = ()) -> list[str]:
	"""What can be typed, one line for each thing."""
	lines = [
		# Translators: Line of the help of the text mode. The moves are typed as shown, in every language.
		_("A move: Nf3, exd5, O-O, e8=Q, or the two squares, g1f3"),
		# Translators: Line of the help of the text mode: typing l says the last move.
		_("l: the last move"),
		# Translators: Line of the help of the text mode. The letters are typed as shown, in every language.
		_("p N: where the white knights are; p n: the black ones; p A, p a: all the pieces of a side"),
		# Translators: Line of the help of the text mode. The letters are typed as shown, in every language.
		_("s e, s 4: the pieces on a file or a rank"),
		# Translators: Line of the help of the text mode. The letters are typed as shown, in every language.
		_("b e4: what is on a square"),
		# Translators: Line of the help of the text mode. The letters are typed as shown, in every language.
		_("a e4: what attacks a square"),
		# Translators: Line of the help of the text mode: typing m counts the material.
		_("m: the material"),
		# Translators: Line of the help of the text mode: typing d opens the window with the position as text.
		_("d: the whole position, in a window"),
	]
	lines += [command.help for command in extra]
	# Translators: Line of the help of the text mode: the F5 key.
	lines.append(_("F5: back to the board with the arrows"))
	return lines


# -- what each board has besides the common commands -----------------------------
# Functions, not constants: the help is translated when it is asked for.


def _clock() -> ExtraCommand:
	# Translators: Line of the help of the text mode: typing c says both clocks.
	return ExtraCommand(CLOCK, ("c", "clock"), _("c: the clocks"))


def _hint(text: str) -> ExtraCommand:
	return ExtraCommand(HINT, ("hint",), text)


def _take_back() -> ExtraCommand:
	# Translators: Line of the help of the text mode: typing u takes the last move back.
	return ExtraCommand(TAKE_BACK, ("u", "undo", "takeback"), _("u: take back the last move"))


def _verdict() -> ExtraCommand:
	# Translators: Line of the help of the text mode in the endgames: typing t asks the tablebase who wins.
	return ExtraCommand(VERDICT, ("t",), _("t: what the tablebase says"))


def _next_and_previous(next_help: str) -> tuple[ExtraCommand, ...]:
	return (
		ExtraCommand(FORWARD, ("next",), next_help),
		# Translators: Line of the help of the text mode. The word prev is typed as shown, in every language.
		ExtraCommand(BACK, ("prev",), _("prev: the previous move")),
	)


def game_commands() -> tuple[ExtraCommand, ...]:
	return (
		_clock(),
		# Translators: Line of the help of the text mode. The word draw is typed as shown, in every language.
		ExtraCommand(DRAW, ("draw",), _("draw: offer a draw, or take the offer back")),
	)


def game_for_two_commands() -> tuple[ExtraCommand, ...]:
	return (
		_clock(),
		# Translators: Line of the help of the text mode in a game between two people. The word draw is typed as shown, in every language.
		ExtraCommand(DRAW, ("draw",), _("draw: offer a draw, or accept the one offered")),
	)


def puzzle_commands() -> tuple[ExtraCommand, ...]:
	return (
		# Translators: Line of the help of the text mode in a puzzle. The word hint is typed as shown, in every language.
		_hint(_("hint: a hint")),
		# Translators: Line of the help of the text mode in a puzzle: typing v plays the right move for the player.
		ExtraCommand(REVEAL, ("v",), _("v: play the expected move")),
		# Translators: Line of the help of the text mode in a puzzle: typing n goes to the next puzzle.
		ExtraCommand(NEXT, ("n", "next"), _("n: the next puzzle")),
		# Translators: Line of the help of the text mode in a puzzle: typing r starts the same puzzle again.
		ExtraCommand(RESTART, ("r", "restart"), _("r: restart this puzzle")),
	)


def _endgame_commands(goal_help: str) -> tuple[ExtraCommand, ...]:
	return (
		ExtraCommand(GOAL, ("g", "goal"), goal_help),
		_verdict(),
		# Translators: Line of the help of the text mode in the endgames. The word hint is typed as shown, in every language.
		_hint(_("hint: the best moves, from the tablebase")),
		# Translators: Line of the help of the text mode in the endgames: typing n goes to another position.
		ExtraCommand(NEXT, ("n", "next"), _("n: another position")),
	)


def drill_commands() -> tuple[ExtraCommand, ...]:
	# Translators: Line of the help of the text mode in an endgame drill: typing g repeats the goal.
	return (_clock(), *_endgame_commands(_("g: the goal")))


def lesson_commands() -> tuple[ExtraCommand, ...]:
	return (
		# Translators: Line of the help of the text mode in an endgame lesson: typing g repeats the rule of the position.
		*_endgame_commands(_("g: the rule, or the question while it is open")),
		_take_back(),
		# Translators: Line of the help of the text mode in an endgame lesson: typing r starts the same position again.
		ExtraCommand(RESTART, ("r", "restart"), _("r: restart this position")),
	)


def replay_commands() -> tuple[ExtraCommand, ...]:
	# Translators: Line of the help of the text mode when a PGN file is replayed. The word next is typed as shown, in every language.
	return _next_and_previous(_("next, or Enter alone: the next move of the game"))


def analysis_commands() -> tuple[ExtraCommand, ...]:
	return (
		# Translators: Line of the help of the text mode on the analysis board. The word next is typed as shown, in every language.
		*_next_and_previous(_("next: the next move")),
		# Translators: Line of the help of the text mode on the analysis board. The letters are typed as shown, in every language.
		ExtraCommand(VARIATIONS, ("v",), _("v: the moves recorded from here; v 2: enter the second one")),
		# Translators: Line of the help of the text mode on the analysis board. The word out is typed as shown, in every language.
		ExtraCommand(LEAVE_VARIATION, ("out",), _("out: leave the variation")),
		_take_back(),
		# Translators: Line of the help of the text mode on the analysis board: typing e asks the engine.
		ExtraCommand(EVALUATE, ("e", "eval"), _("e: evaluate the position; e again while it thinks: longer")),
		# Translators: Line of the help of the text mode on the analysis board. The word review is typed as shown, in every language.
		ExtraCommand(REVIEW_MOVE, ("review",), _("review: the engine judges the move played")),
		# Translators: Line of the help of the text mode on the analysis board: typing x says what the other side threatens.
		ExtraCommand(THREAT, ("x",), _("x: the threat")),
		# Translators: Line of the help of the text mode on the analysis board: typing o names the opening.
		ExtraCommand(OPENING, ("o",), _("o: the opening")),
		# Translators: Line of the help of the text mode on the analysis board: typing t sums up the clocks of an imported game.
		ExtraCommand(CLOCK, ("t",), _("t: the clock of the game")),
		# Translators: Line of the help of the text mode on the analysis board: c alone reads the comment, c and a text writes it.
		ExtraCommand(COMMENT, ("c",), _("c: read the comment of the move; c and a text: write it")),
	)


def read_mark(text: str) -> t.Optional[int]:
	"""The mark typed alone on the analysis board, "!?", as the number PGN gives it; None for anything else."""
	return next((nag for nag, symbol in MOVE_MARK_SYMBOLS.items() if symbol == text.strip()), None)
