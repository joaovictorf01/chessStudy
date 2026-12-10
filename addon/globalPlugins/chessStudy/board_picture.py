# coding: utf-8
# pyright: basic

# This file is covered by the GNU General Public License.
# See the file COPYING.txt for more details.

"""What the board window shows to whoever watches the screen: colors, places and texts.

Free of NVDA and wx imports: `board_painter` puts it on the screen. Nothing
here is spoken or focusable; the screen reader user never depends on it.

The colors follow WCAG 2.2: text has 4.5:1 or more, marks and the arrow 3:1 or
more against every square they can be drawn on (test_board_picture.py), and no
mark is told by color alone: each has its own shape.
"""

from __future__ import annotations

import dataclasses
import enum
import typing

from .paths import import_bundled


with import_bundled():
	import chess
	import chess.svg


# Lichess's brown board.
LIGHT_SQUARE = "#f0d9b5"
DARK_SQUARE = "#b58863"
LIGHT_LAST_MOVE = "#cdd26a"
DARK_LAST_MOVE = "#aaa23a"
CHECK = "#e0201b"
ARROW = "#0f4d14"
# Around the board, and the panel beside it.
BACKGROUND = "#262421"
TEXT = "#f2f0ec"
MUTED_TEXT = "#bab6b0"
SEPARATOR = "#5a5651"
# The last move in the list and the running clock: dark on light.
ACTIVE_BACKGROUND = "#f0d9b5"
ACTIVE_TEXT = "#262421"
# Every mark is drawn over a wider white line, so one of the two stands out on any square.
HALO = "#ffffff"


class Mark(enum.Enum):
	"""What a framed square is; all but the plain focus also have a symbol in the corner."""

	FOCUS = "focus"
	PICKED_UP = "picked up"  # an arrow pointing up
	LEGAL = "legal destination"  # a check mark
	ILLEGAL = "illegal destination"  # a cross


MARK_COLORS = {
	Mark.FOCUS: "#0b4a9e",
	Mark.PICKED_UP: "#6a1f9c",
	Mark.LEGAL: "#0b5a2a",
	Mark.ILLEGAL: "#990f0f",
}

PIECE_SYMBOLS = "KQRBNPkqrbnp"


class MoveRow(typing.NamedTuple):
	"""One line of the move list; an empty text is a move not played, or played before the list starts."""

	number: int
	white: str
	black: str


@dataclasses.dataclass(frozen=True)
class BoardPicture:
	"""A snapshot of everything drawn on the board."""

	pieces: dict[chess.Square, str]  # square -> symbol, as in the FEN
	flipped: bool = False
	last_move: chess.Move | None = None
	draw_arrow: bool = False
	check: chess.Square | None = None
	focus: chess.Square | None = None
	mark: Mark = Mark.FOCUS
	picked_up: chess.Square | None = None

	@classmethod
	def of(cls, board: chess.Board, **kwargs) -> "BoardPicture":
		return cls(
			pieces={square: piece.symbol() for square, piece in board.piece_map().items()},
			last_move=board.move_stack[-1] if board.move_stack else None,
			check=board.king(board.turn) if board.is_check() else None,
			**kwargs,
		)

	def square_color(self, square: chess.Square) -> str:
		light = (chess.square_file(square) + chess.square_rank(square)) % 2 == 1
		if self.last_move and square in (self.last_move.from_square, self.last_move.to_square):
			return LIGHT_LAST_MOVE if light else DARK_LAST_MOVE
		return LIGHT_SQUARE if light else DARK_SQUARE


@dataclasses.dataclass(frozen=True)
class PanelContent:
	"""The texts beside the board."""

	status: str = ""
	moves: tuple[MoveRow, ...] = ()
	message: str = ""  # the last thing spoken that is not a square
	# Name and time of each side, or None in a game without clock.
	clocks: dict[chess.Color, tuple[str, str]] | None = None
	turn: chess.Color = chess.WHITE
	flipped: bool = False


# Below this width the panel would be too narrow to read: only the board is shown.
PANEL_MIN_WINDOW_WIDTH = 480
BOARD_SHARE_OF_WIDTH = 0.7
SQUARES_PER_SIDE = 8.7  # the eight squares and the margins, in squares
COORDINATE_MARGIN = 0.5  # left and bottom, in squares


@dataclasses.dataclass(frozen=True)
class Layout:
	"""Where things go in a window of a given size, in pixels."""

	square: int
	left: int  # of the a or h file
	top: int  # of the top rank
	margin: int  # the strip with the coordinates
	panel: tuple[int, int, int, int] | None  # x, y, width, height

	@classmethod
	def for_size(cls, width: int, height: int, with_panel: bool = True) -> "Layout":
		with_panel = with_panel and width >= PANEL_MIN_WINDOW_WIDTH
		side = min(height, int(width * BOARD_SHARE_OF_WIDTH) if with_panel else width)
		square = max(1, int(side / SQUARES_PER_SIDE))
		margin = int(square * COORDINATE_MARGIN)
		far_margin = max(0, side - 8 * square - margin)
		top = far_margin + max(0, (height - side) // 2)
		panel = None
		if with_panel:
			gap = square // 4
			x = margin + 8 * square + far_margin + gap
			panel = (x, far_margin, max(1, width - x - gap), max(1, height - 2 * far_margin))
			return cls(square, margin, top, margin, panel)
		return cls(square, margin + max(0, (width - side) // 2), top, margin, None)

	def origin(self, square: chess.Square, flipped: bool) -> tuple[int, int]:
		"""The top left corner of a square."""
		column, row = chess.square_file(square), 7 - chess.square_rank(square)
		if flipped:
			column, row = 7 - column, 7 - row
		return self.left + column * self.square, self.top + row * self.square

	def center(self, square: chess.Square, flipped: bool) -> tuple[float, float]:
		x, y = self.origin(square, flipped)
		return x + self.square / 2, y + self.square / 2


def initial_size(screen_width: int, screen_height: int) -> tuple[int, int]:
	"""The window's first size: most of the screen's height, and the panel beside the board."""
	height = int(screen_height * 0.85)
	width = min(int(height / BOARD_SHARE_OF_WIDTH), int(screen_width * 0.95))
	return width, height


def pieces_svg() -> bytes:
	"""The twelve pieces in a row, in the order of PIECE_SYMBOLS: one conversion draws them all."""
	size = chess.svg.SQUARE_SIZE
	pieces = "".join(
		f'<g transform="translate({index * size}, 0)">{chess.svg.PIECES[symbol]}</g>'
		for index, symbol in enumerate(PIECE_SYMBOLS)
	)
	return (
		f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size * len(PIECE_SYMBOLS)} {size}">'
		f"{pieces}</svg>"
	).encode("utf-8")


def move_rows(board: chess.Board) -> tuple[MoveRow, ...]:
	"""The moves that led to the position, in SAN, one row per move number."""
	rows: list[MoveRow] = []
	replay = board.root()
	for move in board.move_stack:
		san = replay.san(move)
		if replay.turn == chess.WHITE:
			rows.append(MoveRow(replay.fullmove_number, san, ""))
		elif rows and rows[-1].number == replay.fullmove_number:
			rows[-1] = rows[-1]._replace(black=san)
		else:
			rows.append(MoveRow(replay.fullmove_number, "", san))
		replay.push(move)
	return tuple(rows)


def clock_text(seconds: float) -> str:
	"""65 -> "1:05"; 5400 -> "1:30:00"."""
	minutes, rest = divmod(max(0, int(seconds)), 60)
	hours, minutes = divmod(minutes, 60)
	return f"{hours}:{minutes:02}:{rest:02}" if hours else f"{minutes}:{rest:02}"


def wrap_text(
	text: str,
	width: float,
	max_lines: int,
	measure: typing.Callable[[str], float],
) -> list[str]:
	"""Breaks `text` in lines no wider than `width`; what does not fit in `max_lines` ends in an ellipsis."""
	lines: list[str] = []
	line = ""
	for word in text.split():
		candidate = f"{line} {word}" if line else word
		if measure(candidate) <= width:
			line = candidate
			continue
		if line:
			lines.append(line)
		# A word wider than the panel, such as a file name or a FEN, is cut where it stops fitting.
		while len(word) > 1 and measure(word) > width:
			fits = next((n for n in range(len(word) - 1, 1, -1) if measure(word[:n]) <= width), 1)
			lines.append(word[:fits])
			word = word[fits:]
		line = word
	if line:
		lines.append(line)
	if len(lines) <= max_lines:
		return lines
	lines = lines[: max(0, max_lines)]
	if lines:
		last = lines[-1]
		while last and measure(last + "…") > width:
			last = last[:-1]
		lines[-1] = last.rstrip(" .") + "…"
	return lines
