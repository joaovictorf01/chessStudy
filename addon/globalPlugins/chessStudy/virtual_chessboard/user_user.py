# coding: utf-8
# pyright: basic

import eventHandler
import queueHandler
import speech.commands
from .. import text_command
from ..i18n import _
from ..signals import game_started_signal
from .user_driven import UserDrivenChessboard


class UserUserChessboard(UserDrivenChessboard):
	supports_text_mode = True
	# In the text mode there is no menu: the other side types draw to accept, and a move declines.
	_draw_to_answer = False

	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)
		game_started_signal.send(self)

	@property
	def prospective(self):
		return self.board.turn

	@prospective.setter
	def prospective(self, value):
		pass

	# Two people at one board: "you" would change every move, so M names the colors.
	@property
	def material_side(self):
		return None

	@property
	def reads_from_black(self):
		return False

	def extra_text_commands(self):
		return text_command.game_for_two_commands()

	def toggle_draw_offer(self):
		if self._draw_to_answer and not self.is_game_over:
			self._draw_to_answer = False
			self.game_drawn()
			return
		super().toggle_draw_offer()

	def toggle_text_mode(self):
		self._draw_to_answer = False
		super().toggle_text_mode()

	def _move_in_text_mode(self, move, pre_speech, post_speech):
		if move in self.board.legal_moves:
			self._draw_to_answer, self.draw_offered = self.draw_offered, False
			if self._draw_to_answer:
				post_speech.append(
					# Translators: Spoken in the text mode after a move with a draw offer; {color} made the offer. The word draw is typed as shown.
					_("{color} is offering a draw. Type draw to accept; a move declines it.").format(
						color=self.side_name(self.board.turn),
					),
				)
		return super().move_piece_and_check_game_status(move, pre_speech, post_speech=post_speech)

	def move_piece_and_check_game_status(self, move, pre_speech=(), post_speech=()):
		post_speech = list(post_speech)
		if self.text_mode:
			return self._move_in_text_mode(move, pre_speech, post_speech)
		if self.draw_offered:
			post_speech.extend(
				[
					speech.commands.BreakCommand(500),
					speech.commands.CallbackCommand(
						lambda: queueHandler.queueFunction(
							queueHandler.eventQueue,
							self.make_opponent_draw_offer,
						),
					),
				],
			)
			self.draw_offered = False
		if self.board.turn is self.prospective:
			post_speech.append(
				speech.commands.CallbackCommand(lambda: eventHandler.queueEvent("gainFocus", self)),
			)
		return super().move_piece_and_check_game_status(move, pre_speech, post_speech=post_speech)
