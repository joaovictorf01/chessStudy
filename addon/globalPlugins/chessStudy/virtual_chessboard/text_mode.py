# coding: utf-8
# pyright: basic

# This file is covered by the GNU General Public License.
# See the file COPYING.txt for more details.

"""The text mode of a board: moves and commands typed in a field, answers kept in a history.

The same board, seen another way: F5 goes from the squares to the field and back
without touching the game. Combined with a board class; the controls are in
`graphical_interface/text_pane.py` and what is typed is read by `text_command.py`.

Two rules, both from Lichess's blind mode. The focus never moves by itself: the
board only remembers the square (`set_focus_to_cell`), and questions are real
dialogs. And each thing is said once: the check is a word at the end of the
move, not a sentence of its own with the king and its attackers after it.
"""

import time
import typing

import eventHandler
import globalVars
import api
import speech
import speech.commands
import wx

from .. import text_command
from ..addon_config import get_move_notation
from ..braille_text import braille_text
from ..i18n import _
from ..notation import render_san, short_style
from ..paths import import_bundled
from ..played_move import PlayedMove
from ..sounds import GameSound
from ..speaking import board_message, speak_next
from ..time_control import NULL_TIME_CONTROL


with import_bundled():
	import chess


# How soon a second press counts as a double one: the default of NVDA's scripts.
DOUBLE_PRESS_SECONDS = 0.5
# Time for Windows to report the focus on the field of a window that has just opened.
OPENING_SPEECH_DELAY_MS = 400


class TextModeMixin:
	# Boards turn this on as they learn the text mode.
	supports_text_mode = False
	text_mode = False
	# A puzzle ends when it is solved, not at the mate: it says its own end.
	says_game_end_in_text_mode = True
	_last_press: tuple[str, float] = ("", 0.0)

	board: typing.Any
	dialog: typing.Any
	prospective: typing.Any
	time_control: typing.Any
	is_game_over: bool
	can_draw: bool
	_focused_cell: int
	_get_game_over_messages: typing.Any
	announce_attackers: typing.Any
	announce_material: typing.Any
	game_over: typing.Any
	save_game: typing.Any
	show_position_text: typing.Any

	def toggle_text_mode(self):
		if globalVars.appArgs.secure:
			return
		if not self.supports_text_mode:
			GameSound.invalid.play()
			# Translators: Spoken when F5 is pressed on a board that has no text mode.
			board_message(_("The text mode is not available on this board."))
			return
		self.text_mode = not self.text_mode
		if self.text_mode:
			self.dialog.show_text_pane()
		else:
			self.dialog.hide_text_pane()

	def extra_text_commands(self) -> tuple[text_command.ExtraCommand, ...]:
		"""The commands of this board that not every board has (see text_command.py)."""
		return ()

	@property
	def reads_from_black(self) -> bool:
		"""Whether a rank is read from h to a, and a file from the eighth rank down."""
		return self.prospective is not None and not self.prospective

	def keep_mode_in_next_window(self):
		"""Before closing this board to open the next one: the next one is in the same mode, whatever the settings say."""
		type(self.dialog).kept_text_mode = self.text_mode

	def say_at_opening(self, say: typing.Callable[[], object]):
		"""What a board says as it opens: in the text mode, after the focus is reported.

		The window coming to the front cuts the speech, and there the focus only
		reaches the field once the board exists.
		"""
		if self.text_mode:
			wx.CallLater(OPENING_SPEECH_DELAY_MS, lambda: say() if self.dialog else None)
		else:
			say()

	def announce_state_change(self):
		"""The focused square may be another thing now (no longer playable, for instance). Not for the field."""
		if not self.text_mode:
			eventHandler.queueEvent("stateChange", api.getFocusObject())

	def side_name(self, color: bool) -> str:
		"""Who plays `color`, as the history and the clocks of the text mode name them."""
		if color == chess.WHITE:
			# Translators: The side that plays the white pieces, beside its clock on the board window.
			return _("White")
		# Translators: The side that plays the black pieces, beside its clock on the board window.
		return _("Black")

	# -- what is said ------------------------------------------------------------

	def _move_line(self, color: bool, move_text: str) -> str:
		# Translators: A move in the history of the text mode: who played it and the move, e.g. "Computer: knight f 6".
		return _("{side}: {move}").format(side=self.side_name(color), move=move_text)

	def _short_move_text(self, move: chess.Move) -> str:
		"""A legal move not played yet, as the text mode says it."""
		return render_san(self.board.san(move), move.uci(), short_style(get_move_notation()))

	def _played_move_text(self, played: PlayedMove, ended: bool) -> str:
		"""A move already played, as the text mode says it."""
		# At the end, the reason ("checkmate") comes in the sentences that follow.
		san = played.san.rstrip("#") if ended else played.san
		return render_san(san, played.move.uci(), short_style(get_move_notation()))

	def _written_move(self, played: PlayedMove, after, ended: bool) -> str:
		"""The entry of a move in the history: who played what on a line, and what was said after it on the next."""
		lines = [self._move_line(played.mover, self._played_move_text(played, ended)), braille_text(after)]
		return "\n".join(line for line in lines if line)

	def say_move_in_text_mode(self, played: PlayedMove, pre_speech=(), post_speech=()):
		"""The move already on the board, once: one sound, the move, and how the game ended if it did."""
		ended = self.says_game_end_in_text_mode and self.board.is_game_over()
		text = self._played_move_text(played, ended)
		sound = self._move_sound(played, ended)
		after = [*pre_speech, *(self._get_game_over_messages() if ended else ()), *post_speech]
		speak_next(
			[
				speech.commands.WaveFileCommand(sound.filename),
				speech.commands.BreakCommand(150),
				text,
				*after,
			],
			written=self._written_move(played, after, ended),
		)
		if ended:
			# Not as a callback inside the speech: typing cuts the speech, and the end would be lost with it.
			self.game_over()

	def _move_sound(self, played: PlayedMove, ended: bool = False) -> GameSound:
		"""One sound for each move: the check's, when it gives check."""
		return GameSound.check if self.board.is_check() and not ended else GameSound(played.sound_name)

	def say_last_move(self):
		if not self.board.move_stack:
			# Translators: Answer to the command l in the text mode before the first move.
			board_message(_("No move played yet."))
			return
		before = self.board.copy()
		move = before.pop()
		text = render_san(before.san(move), move.uci(), short_style(get_move_notation()))
		board_message(self._move_line(before.turn, text))

	def say_clocks(self):
		if self.time_control is NULL_TIME_CONTROL:
			# Translators: Spoken when the clock is asked for in a game without time control.
			board_message(_("No Time Control"))
			return
		remaining = self.time_control.get_remaining_time()
		mine = chess.WHITE if self.prospective is None else self.prospective
		board_message(
			text_command.clocks_text((self.side_name(color), remaining[color]) for color in (mine, not mine)),
		)

	# -- what is typed -----------------------------------------------------------

	def run_text(self, text: str):
		"""Enter on the field: a command, or else a move."""
		if not text.strip():
			self.run_empty_text()
			return
		command = text_command.read_command(text, self.extra_text_commands())
		if command is not None:
			self._run_command(command)
		elif self.is_game_over:
			self.say_no_more_moves()
		else:
			self.play_typed_move(text)

	def run_empty_text(self):
		"""Enter with nothing typed: only the replay of a PGN file has a use for it."""

	def say_no_more_moves(self):
		GameSound.invalid.play()
		# Translators: Spoken when a move is typed in the text mode after the end of the game.
		board_message(_("The game is over."))

	def play_typed_move(self, text: str):
		raise NotImplementedError("the boards with a text mode play what is typed")

	def _run_command(self, command: text_command.TextCommand):
		style = short_style(get_move_notation())
		name, argument = command.name, command.argument
		if name in (text_command.BOARD, text_command.ATTACKERS):
			square = text_command.read_square(argument) if argument else self._focused_cell
			if square is None:
				board_message(text_command.square_problem(argument))
				return
			# The square is remembered: F5 goes back to the board on it.
			self.set_focus_to_cell(square)  # pyright: ignore[reportAttributeAccessIssue]
			if name == text_command.BOARD:
				board_message(text_command.square_text(self.board, square, style))
			else:
				self.announce_attackers(square)
		elif name == text_command.PIECES:
			board_message(text_command.pieces_text(self.board, argument, style))
		elif name == text_command.SCAN:
			board_message(text_command.scan_text(self.board, argument, style, self.reads_from_black))
		elif name == text_command.LAST:
			self.say_last_move()
		elif name == text_command.CLOCK:
			self.say_clocks()
		elif name == text_command.MATERIAL:
			self.announce_material()
		elif name == text_command.POSITION:
			self.show_position_text()
		elif name == text_command.DRAW:
			self.toggle_draw_offer()
		elif name == text_command.HELP:
			board_message("\n".join(text_command.help_lines(self.extra_text_commands())))

	def toggle_draw_offer(self):
		"""Offers a draw or takes the offer back, on the boards where there is someone to accept it."""

	def pressed_twice(self, key: str) -> bool:
		"""Whether `key` was pressed just before too: what `getLastScriptRepeatCount` tells on the board."""
		now = time.monotonic()
		last_key, last_time = self._last_press
		twice = last_key == key and now - last_time <= DOUBLE_PRESS_SECONDS
		self._last_press = ("", 0.0) if twice else (key, now)
		return twice

	def text_mode_keys(self) -> dict[str, typing.Callable[[], object]]:
		"""The board's own keys that also work in the field and the history."""
		return {"control+s": self.save_game, "control+d": self.toggle_draw_offer}
