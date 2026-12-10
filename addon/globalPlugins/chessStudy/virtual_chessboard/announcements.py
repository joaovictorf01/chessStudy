# coding: utf-8
# pyright: basic

# This file is covered by the GNU General Public License.
# See the file COPYING.txt for more details.

"""What A, M and F1 / Shift+F1 say about the position. Combined with a board class.

Split out of base.py so the board file keeps to squares, moves and the game's
end. The counting itself is in board_geometry.py, where it is tested.
"""

import itertools
import typing

import speech
import speech.commands

from .. import material_text
from ..i18n import _
from ..paths import import_bundled
from ..speaking import board_message, intersperse, speak_next


with import_bundled():
	import chess


class AnnouncementsMixin:
	board: typing.Any
	prospective: typing.Any

	@property
	def material_side(self) -> typing.Optional[bool]:
		"""Whose side M counts from: the player's, or None to name the colors. Boards without a fixed player override with None."""
		return self.prospective

	get_piece_name_at_square: typing.Any
	spoken_square_name: typing.Any

	def announce_attackers(self, cell_index, announce_piece_name=False):
		piece = self.board.piece_at(cell_index)
		if piece is not None:
			attacking_color = not piece.color
			attackers = list(self.board.attackers(attacking_color, cell_index))
		else:
			attackers = list(self.board.attackers(not self.board.turn, cell_index))
		attackers.sort()
		if not attackers:
			# Translators: Spoken when the focused square has no attackers.
			board_message(_("This square is not under attack"))
			return
		spoken_commands = []
		if announce_piece_name:
			piece_name = self.get_piece_name_at_square(cell_index)
			spoken_commands.append(f"{piece_name}")
			spoken_commands.append(speech.commands.BreakCommand(250))
		spoken_commands += [
			# Translators: Spoken before the list of pieces attacking a square.
			_("Attacked by"),
			speech.commands.BreakCommand(250),
		]
		for attacking_square in attackers:
			spoken_commands += [
				# Translators: One attacker of a square, e.g. "knight at f3".
				_("{piece} at {square}").format(
					piece=self.get_piece_name_at_square(attacking_square),
					square=self.spoken_square_name(attacking_square),
				),
				speech.commands.BreakCommand(350),
			]
		speak_next(spoken_commands)

	def announce_material(self):
		"""Counts material from a snapshot of the board, type by type, and gives the balance.

		No trade history: it's what's on the board right now, from the player's
		side, or by color on a board without a player (see material_text.py).
		"""
		sentences = material_text.material_sentences(self.board, self.material_side)
		speak_next(intersperse(sentences, speech.commands.BreakCommand(150)))

	def announce_player_overview(self, color):
		square_set = itertools.chain(
			*[self.board.pieces(piece_type, color) for piece_type in sorted(chess.PIECE_TYPES, reverse=True)],
		)
		spoken_commands = [
			f"{self.get_piece_name_at_square(square)}, {self.spoken_square_name(square)}"
			for square in square_set
		]
		speak_next(intersperse(spoken_commands, speech.commands.BreakCommand(250)))
