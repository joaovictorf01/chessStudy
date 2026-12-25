# This file is covered by the GNU General Public License.
# See the file COPYING.txt for more details.

"""The commands of the text mode (README, "Text mode"): Lichess's letters, and never a move."""

import unittest

from chessStudy import text_command
from chessStudy.notation import ANNA, DESCRIPTIVE, LITERATE, NOTATION_STYLES, SAN, short_style
from chessStudy.paths import import_bundled
from chessStudy.text_command import TextCommand, read_command

with import_bundled():
	import chess
	import chess.pgn


EVERY_BOARD = {
	"game": text_command.game_commands(),
	"game for two": text_command.game_for_two_commands(),
	"puzzle": text_command.puzzle_commands(),
	"drill": text_command.drill_commands(),
	"lesson": text_command.lesson_commands(),
	"replay": text_command.replay_commands(),
	"analysis": text_command.analysis_commands(),
}


class ReadCommandTest(unittest.TestCase):
	def test_letters_and_words_are_the_same_command(self):
		for text in ("l", "last", "L", " last ", "/l"):
			with self.subTest(text=text):
				self.assertEqual(read_command(text), TextCommand(text_command.LAST))
		self.assertEqual(read_command("help"), read_command("h"))
		self.assertEqual(read_command("board e4"), read_command("b e4"))

	def test_the_argument_keeps_its_case(self):
		self.assertEqual(read_command("p N"), TextCommand(text_command.PIECES, "N"))
		self.assertEqual(read_command("P  n "), TextCommand(text_command.PIECES, "n"))

	def test_this_addons_own_commands(self):
		self.assertEqual(read_command("m"), TextCommand(text_command.MATERIAL))
		self.assertEqual(read_command("d"), TextCommand(text_command.POSITION))
		self.assertEqual(read_command("a e4"), TextCommand(text_command.ATTACKERS, "e4"))

	def test_some_commands_only_where_the_board_has_them(self):
		game = text_command.game_commands()
		self.assertEqual(read_command("draw", game), TextCommand(text_command.DRAW))
		self.assertEqual(read_command("clock", game), read_command("c", game))
		self.assertIsNone(read_command("draw"))
		puzzle = text_command.puzzle_commands()
		self.assertEqual(read_command("v", puzzle), TextCommand(text_command.REVEAL))
		self.assertEqual(read_command("hint", puzzle), TextCommand(text_command.HINT))
		self.assertEqual(read_command("n", puzzle), read_command("next", puzzle))
		self.assertEqual(read_command("r", puzzle), read_command("restart", puzzle))
		for text in ("v", "hint", "n", "r"):
			with self.subTest(text=text):
				self.assertIsNone(read_command(text))

	def test_a_letter_may_be_another_thing_on_another_board(self):
		analysis = text_command.analysis_commands()
		self.assertEqual(
			read_command("c Good move", analysis),
			TextCommand(text_command.COMMENT, "Good move"),
		)
		self.assertEqual(read_command("v 2", analysis), TextCommand(text_command.VARIATIONS, "2"))
		self.assertEqual(read_command("next", analysis), TextCommand(text_command.FORWARD))
		self.assertEqual(read_command("t", text_command.lesson_commands()), TextCommand(text_command.VERDICT))

	def test_no_board_has_two_commands_with_the_same_word(self):
		for name, extra in EVERY_BOARD.items():
			with self.subTest(board=name):
				words = [word for command in extra for word in command.words]
				self.assertEqual(len(words), len(set(words)))
				for word in words:
					self.assertIsNone(read_command(word), f"{word} is a common command")

	def test_a_mark_typed_alone(self):
		self.assertEqual(text_command.read_mark("!?"), chess.pgn.NAG_SPECULATIVE_MOVE)
		self.assertEqual(text_command.read_mark(" ? "), chess.pgn.NAG_MISTAKE)
		self.assertIsNone(text_command.read_mark("Nf3!?"))

	def test_moves_are_not_commands(self):
		for text in ("e4", "b4", "bxc4", "Bc4", "a4", "d5", "c5", "O-O", "g1f3", "g1 f3", "e8=Q", "", "/"):
			with self.subTest(text=text):
				self.assertIsNone(read_command(text))
				for extra in EVERY_BOARD.values():
					self.assertIsNone(read_command(text, extra))


class SquareTest(unittest.TestCase):
	def test_reads_a_square(self):
		self.assertEqual(text_command.read_square("e4"), chess.E4)
		self.assertEqual(text_command.read_square("E4"), chess.E4)

	def test_what_is_not_a_square(self):
		for text in ("", "e9", "i1", "e44"):
			with self.subTest(text=text):
				self.assertIsNone(text_command.read_square(text))

	def test_what_stands_on_it(self):
		board = chess.Board()
		self.assertEqual(text_command.square_text(board, chess.E1, SAN), "e1 white king")
		self.assertEqual(text_command.square_text(board, chess.F3, ANNA), "felix 3 empty")


class PiecesTest(unittest.TestCase):
	def test_capital_letter_is_white(self):
		board = chess.Board()
		self.assertEqual(text_command.pieces_text(board, "N", SAN), "White, knights: b1, g1")
		self.assertEqual(text_command.pieces_text(board, "n", SAN), "Black, knights: b8, g8")

	def test_all_the_pieces_of_a_side(self):
		board = chess.Board("4k3/8/8/8/8/8/4P3/R3K3 w - - 0 1")
		self.assertEqual(text_command.pieces_text(board, "A", SAN), "White, king: e1; rook: a1; pawn: e2")
		self.assertEqual(text_command.pieces_text(board, "a", SAN), "Black, king: e8")

	def test_none_left(self):
		board = chess.Board("4k3/8/8/8/8/8/8/4K3 w - - 0 1")
		self.assertEqual(text_command.pieces_text(board, "q", SAN), "Black, queen: none")

	def test_says_how_to_type_it(self):
		for argument in ("", "x", "nn"):
			with self.subTest(argument=argument):
				self.assertIn("p N", text_command.pieces_text(chess.Board(), argument, SAN))


class ScanTest(unittest.TestCase):
	def test_file_and_rank(self):
		board = chess.Board("4k3/8/8/8/4P3/8/8/R3K3 w - - 0 1")
		self.assertEqual(
			text_command.scan_text(board, "e", SAN),
			"e1 white king, e4 white pawn, e8 black king",
		)
		self.assertEqual(text_command.scan_text(board, "1", ANNA), "anna 1 white rook, eva 1 white king")

	def test_from_the_black_side(self):
		board = chess.Board("4k3/8/8/8/4P3/8/8/R3K3 w - - 0 1")
		self.assertEqual(
			text_command.scan_text(board, "E", SAN, from_black=True),
			"e8 black king, e4 white pawn, e1 white king",
		)

	def test_empty_and_unreadable(self):
		board = chess.Board("4k3/8/8/8/8/8/8/4K3 w - - 0 1")
		self.assertEqual(text_command.scan_text(board, "4", SAN), "Rank 4: empty.")
		self.assertEqual(text_command.scan_text(board, "a", ANNA), "File anna: empty.")
		self.assertIn("s 4", text_command.scan_text(board, "", SAN))


class ClockAndHelpTest(unittest.TestCase):
	def test_both_clocks(self):
		self.assertEqual(
			text_command.clocks_text([("You", 298.4), ("Computer", 300)]),
			"You: 4:58, Computer: 5:00",
		)

	def test_help_lists_only_what_the_board_has(self):
		common = text_command.help_lines()
		for name, extra in EVERY_BOARD.items():
			with self.subTest(board=name):
				self.assertEqual(len(text_command.help_lines(extra)), len(common) + len(extra))


class ShortStyleTest(unittest.TestCase):
	def test_only_the_full_sentence_is_replaced(self):
		self.assertEqual(short_style(DESCRIPTIVE), LITERATE)
		for style, _label in NOTATION_STYLES:
			if style != DESCRIPTIVE:
				self.assertEqual(short_style(style), style)
