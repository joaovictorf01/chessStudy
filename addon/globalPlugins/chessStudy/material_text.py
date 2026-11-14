# coding: utf-8
# pyright: basic

# This file is covered by the GNU General Public License.
# See the file COPYING.txt for more details.

"""The sentences M says, free of NVDA imports so the tests reach them.

On a board with a player (a game against the computer, a puzzle, an endgame),
the count is from the player's side: "rooks: 2 to 1", "You are up 5".
On a board without one (analysis, editor, a PGN replay, two people on one
board), it names the colors, White first: "rooks: White 2, Black 1",
"White is up 5". Which side is at the bottom does not change it.
"""

import typing as t

from .board_geometry import count_material
from .i18n import _
from .paths import import_bundled

with import_bundled():
	import chess


def material_sentences(board: "chess.Board", side: t.Optional[bool]) -> list[str]:
	"""What M says, one sentence per item; `side` is the player's color, None to name the colors."""
	by_color = side is None
	material = count_material(board, chess.WHITE if by_color else side)
	lines = [
		# Translators: Plural piece name in the material count.
		(_("queens"), *material.queens),
		# Translators: Plural piece name in the material count.
		(_("rooks"), *material.rooks),
		# Translators: Bishops and knights together, in the material count.
		(_("minor pieces"), *material.minor_pieces),
		# Translators: Plural piece name in the material count.
		(_("pawns"), *material.pawns),
	]
	# Translators: Heading of the material count announcement.
	sentences = [_("Material.")]
	for label, first, second in lines:
		if by_color:
			sentences.append(
				# Translators: One line of the material count on a board without a player, e.g. "rooks: White 2, Black 1.".
				_("{pieces}: White {white}, Black {black}.").format(pieces=label, white=first, black=second),
			)
		else:
			sentences.append(
				# Translators: One line of the material count, e.g. "rooks: 2 to 1.".
				_("{pieces}: {mine} to {theirs}.").format(pieces=label, mine=first, theirs=second),
			)
	sentences.append(_balance(material.balance, by_color))
	pair = _bishop_pair(material.bishop_pair, by_color)
	if pair:
		sentences.append(pair)
	return sentences


def _balance(balance: int, by_color: bool) -> str:
	if balance == 0:
		# Translators: Spoken when both sides have the same material.
		return _("Material is even.")
	points = abs(balance)
	if by_color:
		if balance > 0:
			# Translators: Material balance on a board without a player, in pawn units.
			return _("White is up {points}.").format(points=points)
		# Translators: Material balance on a board without a player, in pawn units.
		return _("Black is up {points}.").format(points=points)
	if balance > 0:
		# Translators: Material balance in the player's favor, in pawn units.
		return _("You are up {points}.").format(points=points)
	# Translators: Material balance against the player, in pawn units.
	return _("You are down {points}.").format(points=points)


def _bishop_pair(owner: t.Optional[bool], by_color: bool) -> t.Optional[str]:
	if owner is None:
		return None
	if by_color:
		if owner:
			# Translators: Spoken in the material count on a board without a player.
			return _("White has the bishop pair.")
		# Translators: Spoken in the material count on a board without a player.
		return _("Black has the bishop pair.")
	if owner:
		# Translators: Spoken in the material count.
		return _("You have the bishop pair.")
	# Translators: Spoken in the material count.
	return _("Opponent has the bishop pair.")
