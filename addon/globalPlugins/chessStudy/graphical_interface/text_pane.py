# coding: utf-8
# pyright: basic

# This file is covered by the GNU General Public License.
# See the file COPYING.txt for more details.

"""The controls of the text mode, under the picture of the board: the field, the history, the pieces and the actions.

Real wx controls, unlike the board: the caret, the selection, the echo of what
is typed and the braille of an edit field are the screen reader's own. Nothing
here knows chess; the board answers through the callbacks.
"""

import typing

import wx

from ..i18n import _


_KEY_NAMES = {
	wx.WXK_RETURN: "enter",
	wx.WXK_NUMPAD_ENTER: "enter",
	wx.WXK_LEFT: "leftarrow",
	wx.WXK_RIGHT: "rightarrow",
	wx.WXK_UP: "uparrow",
	wx.WXK_DOWN: "downarrow",
	wx.WXK_HOME: "home",
	wx.WXK_END: "end",
	wx.WXK_PAGEUP: "pageup",
	wx.WXK_PAGEDOWN: "pagedown",
	wx.WXK_F1: "f1",
	wx.WXK_F2: "f2",
	wx.WXK_F7: "f7",
}


def _key_name(event: wx.KeyEvent) -> str:
	"""The key as the board's gestures write it: "control+n", "control+shift+r"."""
	key = event.GetKeyCode()
	name = _KEY_NAMES.get(key) or (chr(key).lower() if 32 < key < 127 else "")
	modifiers = [("control", event.ControlDown()), ("alt", event.AltDown()), ("shift", event.ShiftDown())]
	return "+".join([modifier for modifier, down in modifiers if down] + [name])


class TextPane(wx.Panel):
	def __init__(
		self,
		parent: wx.Window,
		*,
		on_text: typing.Callable[[str], object],
		on_leave_text_mode: typing.Callable[[], object],
		on_escape: typing.Callable[[], object],
		get_actions: typing.Callable[[], typing.Sequence[tuple[str, typing.Callable[[], object]]]],
		get_keys: typing.Callable[[], typing.Mapping[str, typing.Callable[[], object]]],
	):
		super().__init__(parent, style=wx.TAB_TRAVERSAL)
		self._on_text = on_text
		self._on_leave_text_mode = on_leave_text_mode
		self._on_escape = on_escape
		self._get_actions = get_actions
		self._get_keys = get_keys
		# The label goes right before its control: that is how Windows names the control.
		# Translators: Label of the field of the text mode, where moves (Nf3) and commands (h for help) are typed.
		entry_label = wx.StaticText(self, label=_("Move or command:"))
		self.entry = wx.TextCtrl(self, style=wx.TE_PROCESS_ENTER)
		# Translators: Label of the read-only text of the text mode with everything said during the game.
		history_label = wx.StaticText(self, label=_("History:"))
		self.history = wx.TextCtrl(self, style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_DONTWRAP)
		# Translators: Label of the read-only text of the text mode with where each piece is now, White's and then Black's.
		pieces_label = wx.StaticText(self, label=_("Pieces:"))
		self.pieces = wx.TextCtrl(self, style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_DONTWRAP)
		# Translators: Button of the text mode that opens a menu with the actions of the board.
		self.actions = wx.Button(self, label=_("Actions"))
		border = self.FromDIP(6)
		sizer = wx.BoxSizer(wx.VERTICAL)
		entry_row = wx.BoxSizer(wx.HORIZONTAL)
		entry_row.Add(entry_label, flag=wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, border=border)
		entry_row.Add(self.entry, proportion=1)
		sizer.Add(entry_row, flag=wx.EXPAND | wx.ALL, border=border)
		texts = wx.BoxSizer(wx.HORIZONTAL)
		for label, control in ((history_label, self.history), (pieces_label, self.pieces)):
			column = wx.BoxSizer(wx.VERTICAL)
			column.Add(label)
			column.Add(control, proportion=1, flag=wx.EXPAND)
			texts.Add(column, proportion=1, flag=wx.EXPAND | wx.LEFT | wx.RIGHT, border=border)
		sizer.Add(texts, proportion=1, flag=wx.EXPAND)
		sizer.Add(self.actions, flag=wx.ALL, border=border)
		self.SetSizer(sizer)
		self.entry.Bind(wx.EVT_TEXT_ENTER, self._on_enter)
		self.actions.Bind(wx.EVT_BUTTON, self._on_actions)
		self.Bind(wx.EVT_CHAR_HOOK, self._on_key)
		self._last_focused: wx.Window = self.entry
		self._focus_to_restore: wx.Window | None = None
		self.Bind(wx.EVT_CHILD_FOCUS, self._on_child_focus)

	def has_focus(self) -> bool:
		focused = wx.Window.FindFocus()
		return focused is not None and focused in (self.entry, self.history, self.pieces, self.actions)

	def _on_child_focus(self, event):
		self._last_focused = event.GetWindow()
		event.Skip()

	def window_minimized(self, minimized: bool) -> None:
		"""The focus comes back where it was when the window is restored.

		wx does it by itself, except with another window of NVDA open: then it
		goes to an older control, whose own focus event must not count.
		"""
		if minimized:
			self._focus_to_restore = self._last_focused
		elif self._focus_to_restore is not None:
			wx.CallAfter(self._restore_focus)

	def _restore_focus(self):
		window, self._focus_to_restore = self._focus_to_restore, None
		if self and window is not None and self.IsShownOnScreen() and not window.HasFocus():
			window.SetFocus()

	def add_to_history(self, text: str) -> None:
		"""Adds an entry at the end, without moving whoever is reading an older one."""
		reading = self.history.HasFocus()
		selection = self.history.GetSelection()
		if not self.history.IsEmpty():
			self.history.AppendText("\n")
		start = self.history.GetLastPosition()
		self.history.AppendText(text)
		if reading:
			self.history.SetSelection(*selection)
		else:
			# Tab to the history lands on the start of the newest entry.
			self.history.SetInsertionPoint(start)

	def show_pieces(self, text: str) -> None:
		"""The position changed: whoever is reading the pieces stays on the same line."""
		if text == self.pieces.GetValue():
			return
		line = 0
		if self.pieces.HasFocus():
			_ok, _column, line = self.pieces.PositionToXY(self.pieces.GetInsertionPoint())
		self.pieces.ChangeValue(text)
		line = min(line, self.pieces.GetNumberOfLines() - 1)
		self.pieces.SetInsertionPoint(self.pieces.XYToPosition(0, line))

	def _on_enter(self, event):
		text = self.entry.GetValue()
		self.entry.Clear()
		self._on_text(text)

	def _on_key(self, event):
		key = event.GetKeyCode()
		if not event.HasAnyModifiers() and key == wx.WXK_F5:
			self._on_leave_text_mode()
		elif not event.HasAnyModifiers() and key == wx.WXK_ESCAPE:
			self._on_escape()
		elif action := self._get_keys().get(_key_name(event)):
			# After the key is done with, so what the action says is not cut by it.
			wx.CallAfter(action)
		else:
			event.Skip()

	def _on_actions(self, event):
		menu = wx.Menu()
		for label, callback in self._get_actions():
			item = menu.Append(wx.ID_ANY, label)
			# After the menu has closed, so what the action says is not cut by the focus coming back.
			menu.Bind(wx.EVT_MENU, lambda _event, action=callback: wx.CallAfter(action), item)
		self.actions.PopupMenu(menu)
		menu.Destroy()
