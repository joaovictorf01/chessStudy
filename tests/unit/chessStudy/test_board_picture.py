# This file is covered by the GNU General Public License.
# See the file COPYING.txt for more details.

"""The picture of the board: the contrast WCAG asks for, the board inside the window, the list of moves."""

import unittest

from chessStudy import board_picture as bp
from chessStudy.paths import import_bundled

with import_bundled():
	import chess


def luminance(color: str) -> float:
	"""Relative luminance, as WCAG defines it."""
	channels = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
	red, green, blue = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels)
	return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast(one: str, other: str) -> float:
	lighter, darker = sorted((luminance(one), luminance(other)), reverse=True)
	return (lighter + 0.05) / (darker + 0.05)


class TestBoardPicture(unittest.TestCase):
	def test_contrast(self):
		for text in (bp.TEXT, bp.MUTED_TEXT):
			self.assertGreaterEqual(contrast(text, bp.BACKGROUND), 4.5, text)
		self.assertGreaterEqual(contrast(bp.ACTIVE_TEXT, bp.ACTIVE_BACKGROUND), 4.5)
		for square in (bp.LIGHT_SQUARE, bp.DARK_SQUARE, bp.LIGHT_LAST_MOVE, bp.DARK_LAST_MOVE):
			self.assertGreaterEqual(contrast(bp.ARROW, square), 3, square)
			for mark, color in bp.MARK_COLORS.items():
				self.assertGreaterEqual(contrast(color, bp.HALO), 3, mark)
				best = max(contrast(color, square), contrast(bp.HALO, square))
				self.assertGreaterEqual(best, 3, (mark, square))

	def test_the_board_fits_in_the_window(self):
		for width, height in ((1366, 768), (3840, 2100), (600, 900), (320, 320)):
			layout = bp.Layout.for_size(width, height)
			self.assertLessEqual(layout.top + 8 * layout.square + layout.margin, height)
			right = layout.panel[0] if layout.panel else width
			self.assertLessEqual(layout.left + 8 * layout.square, right)

	def test_move_rows(self):
		board = chess.Board("4k3/8/8/8/8/8/4P3/4K3 b - - 0 12")
		for san in ("Kd7", "e4", "Kd6"):
			board.push_san(san)
		self.assertEqual(bp.move_rows(board), ((12, "", "Kd7"), (13, "e4", "Kd6")))


if __name__ == "__main__":
	unittest.main()
