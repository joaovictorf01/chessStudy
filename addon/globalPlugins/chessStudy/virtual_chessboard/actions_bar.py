# coding: utf-8
# pyright: basic

# This file is covered by the GNU General Public License.
# See the file COPYING.txt for more details.

"""The bar Tab opens on every board: its buttons, and moving the focus between it and the board.

The trainers, the analysis board and the editor install their own actions; the
other boards get the ones of a game. The Tab and Shift+Tab keys are in
`BaseChessboardCell`, because NVDA only binds the `script_*` methods a class
defines itself (baseObject.ScriptableType).
"""

import typing

import controlTypes
import eventHandler
import globalVars
import queueHandler

from ..i18n import _
from .ui_components import MenuItemObject, MenuObject


class TrainingActionItem(MenuItemObject):
	role = controlTypes.Role.BUTTON

	def __init__(self, *args, callback, **kwargs):
		super().__init__(*args, **kwargs)
		self.callback = callback
		self.bindGesture("kb:tab", "go_next")
		self.bindGesture("kb:shift+tab", "go_prev")
		self.bindGesture("kb:rightarrow", "go_next")
		self.bindGesture("kb:leftarrow", "go_prev")


class TrainingActionsBar(MenuObject):
	role = controlTypes.Role.TOOLBAR
	use_default_navigation_scripts = False

	def __init__(self, *args, items, **kwargs):
		super().__init__(*args, **kwargs)
		action_items = [
			TrainingActionItem(parent=self, name=name, callback=callback) for name, callback in items
		]
		self.init_container_state(
			action_items,
			on_top_edge=self.parent.focus_board_from_actions,
			on_bottom_edge=self.parent.focus_board_from_actions,
		)

	def close_menu(self):
		self.parent.focus_board_from_actions()

	def on_item_activated(self, item):
		item.callback()


class ActionsBarMixin:
	"""Moves the focus between a board and its actions bar. Combined with a board class."""

	_actions_bar: typing.Any = None
	_current_focused_object: typing.Any
	_focused_cell: int
	# The bar in use has the actions of a game, which change with it: made again each time it opens.
	_is_game_bar = True
	can_draw: bool
	is_game_over: bool
	save_game: typing.Any
	set_focus_to_cell: typing.Any
	show_position_text: typing.Any
	toggle_draw_offer: typing.Any
	toggle_text_mode: typing.Any

	def install_actions_bar(self, name, items):
		"""`items` is a list of (label, callback); Tab lands on the first, Shift+Tab on the last."""
		self._actions_bar = TrainingActionsBar(parent=self, name=name, items=items)
		self._is_game_bar = False
		return self._actions_bar

	def text_mode_item(self):
		"""The first action of the bars, so Tab and Enter lead to a field that takes a move."""
		# Translators: Button of the actions bars, with its key: changes to the text mode, where moves and commands are typed.
		return (_("Text mode, F5"), self._text_mode_from_actions)

	def _text_mode_from_actions(self):
		# Not through the board: the focus goes straight to the field.
		self._current_focused_object = None
		self.toggle_text_mode()

	def _install_game_bar(self):
		items = [
			self.text_mode_item(),
			# Translators: Button of the actions bars: opens the position as text, with its key.
			(_("Position as text, D"), self._from_actions(self.show_position_text)),
		]
		if not globalVars.appArgs.secure:
			# Translators: Tab bar action, with its key: saves the game as a PGN file.
			items.append((_("Save, Control+S"), self._from_actions(self.save_game)))
		if self.can_draw and not self.is_game_over:
			items.append(
				(
					# Translators: Tab bar action, with its key: offers a draw to the other side, or takes back the offer made.
					_("Offer a draw, or take the offer back, Control+D"),
					self._from_actions(self.toggle_draw_offer),
				),
			)
		# Translators: Tab bar action that returns to the board.
		items.append((_("Back to board"), self.focus_board_from_actions))
		# Translators: Name of the Tab bar on the game boards and in a PGN replay.
		self.install_actions_bar(name=_("Game actions"), items=items)
		self._is_game_bar = True

	def text_mode_actions(self):
		"""The actions of the bar on the Actions button of the text mode, without the two that are only for the board."""
		if self._is_game_bar:
			self._install_game_bar()
		only_on_board = {self.text_mode_item()[0], _("Back to board")}
		actions = [(item.name, item.callback) for item in self._actions_bar if item.name not in only_on_board]
		# Translators: Action of the text mode: goes back to the board read with the arrow keys.
		actions.append((_("Board with the arrows"), self.toggle_text_mode))
		return actions

	def focus_action_bar(self, reverse=False):
		if self._is_game_bar:
			self._install_game_bar()
		self._current_focused_object = self._actions_bar
		self._actions_bar.set_current(len(self._actions_bar) - 1 if reverse else 0)
		eventHandler.executeEvent("gainFocus", self._actions_bar)

	def focus_board_from_actions(self):
		self._current_focused_object = None
		self.set_focus_to_cell(self._focused_cell)

	def _from_actions(self, action):
		"""An action run from the bar: back to the board first, so what it says is heard there.

		The endgame boards override this: their actions move the focus themselves.
		"""

		def run():
			self.focus_board_from_actions()
			queueHandler.queueFunction(queueHandler.eventQueue, action)

		return run
