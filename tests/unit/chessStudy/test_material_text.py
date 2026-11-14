# This file is covered by the GNU General Public License.
# See the file COPYING.txt for more details.

"""What M says (README, "Keyboard commands on the board")."""

import unittest

from chessStudy.material_text import material_sentences
from chessStudy.paths import import_bundled

with import_bundled():
	import chess

# White is up a rook and has the bishop pair; Black has one bishop.
WHITE_UP_ROOK = "r3k3/8/8/8/8/8/8/R2BKB1R w - - 0 1"
BLACK_UP_ROOK = "r2bkb1r/8/8/8/8/8/8/R3K3 w - - 0 1"


class MaterialSentencesTest(unittest.TestCase):
	def test_player_side_says_you(self):
		sentences = material_sentences(chess.Board(BLACK_UP_ROOK), chess.BLACK)
		self.assertIn("rooks: 2 to 1.", sentences)
		self.assertIn("You are up 11.", sentences)
		self.assertIn("You have the bishop pair.", sentences)

	def test_player_side_down(self):
		sentences = material_sentences(chess.Board(BLACK_UP_ROOK), chess.WHITE)
		self.assertIn("rooks: 1 to 2.", sentences)
		self.assertIn("You are down 11.", sentences)
		self.assertIn("Opponent has the bishop pair.", sentences)

	def test_no_player_names_the_colors_white_first(self):
		sentences = material_sentences(chess.Board(BLACK_UP_ROOK), None)
		self.assertEqual(sentences[0], "Material.")
		self.assertIn("rooks: White 1, Black 2.", sentences)
		self.assertIn("Black is up 11.", sentences)
		self.assertIn("Black has the bishop pair.", sentences)
		self.assertFalse(any("You" in sentence for sentence in sentences))

	def test_no_player_white_up(self):
		sentences = material_sentences(chess.Board(WHITE_UP_ROOK), None)
		self.assertIn("White is up 11.", sentences)
		self.assertIn("White has the bishop pair.", sentences)

	def test_even(self):
		for side in (chess.WHITE, chess.BLACK, None):
			sentences = material_sentences(chess.Board(), side)
			self.assertEqual(sentences[-1], "Material is even.")
