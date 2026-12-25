# coding: utf-8
# pyright: basic

import dataclasses
import math
import os
import subprocess
from typing import TYPE_CHECKING, Callable

import wx
import queueHandler
import eventHandler
import gui
from io import BytesIO
from logHandler import log
from . import board_painter
from .board_picture import (
	BACKGROUND,
	PIECE_SYMBOLS,
	SQUARES_PER_SIDE,
	BoardPicture,
	Layout,
	PanelContent,
	clock_text,
	initial_size,
	move_rows,
	pieces_svg,
)
from .addon_config import get_move_notation, get_open_in_text_mode
from .game_elements import GameInfo
from .i18n import _

if TYPE_CHECKING:
	from .virtual_chessboard.base import BaseVirtualChessboard
from .graphical_interface.text_pane import TextPane
from .paths import BIN_DIRECTORY, import_bundled
from .position_text import pieces_by_side, status_line
from .sounds import GameSound
from .signals import chessboard_closed_signal, chessboard_signals, text_spoken_signal
from .concurrency import LatestWins, call_threaded
from .time_control import NullChessTimeControl


with import_bundled():
	import chess

TIME_CHECK_INTERVAL = 1000
TIME_NOTIFICATION_MINUTES = 7
RSVG_CONVERT_EXECUTABLE = os.path.join(BIN_DIRECTORY, "rsvg_convert", "rsvg_convert.exe")


class ChessboardDialog(wx.Frame):
	"""The window of a board.

	The board the user navigates is made of NVDA objects (`virtual_chessboard`);
	what is drawn here is only for whoever watches the screen, and nothing in it
	takes the focus. In the text mode (F5), real controls under the picture do
	(`TextPane`), and the board leaves the focus with them.
	"""

	# The board that had the focus last: what is spoken belongs to it.
	_last_focused: "ChessboardDialog | None" = None
	# The mode of the board the next one replaces (the next endgame position); None: the one in the settings.
	kept_text_mode: "bool | None" = None

	def __init__(self, chessboard_class, **vboard_kwargs):
		super().__init__()
		# Translators: Title of the chessboard window.
		super().Create(
			title=_("Chess Board"),
			parent=gui.mainFrame,
			style=wx.DEFAULT_FRAME_STYLE | wx.CLIP_CHILDREN,
		)
		self.chessboard_class = chessboard_class
		self.vboard_kwargs = vboard_kwargs
		# Translators: Accessible name of the chessboard window.
		self.SetName(_("Chessboard"))
		self.SetBackgroundStyle(wx.BG_STYLE_PAINT)
		screen = wx.GetClientDisplayRect()
		self.SetMinSize(self.FromDIP(wx.Size(320, 320)))
		self.SetSize(wx.Size(*initial_size(screen.width, screen.height)))
		self.CenterOnScreen()
		self._picture: "BoardPicture | None" = None
		self._panel = PanelContent()
		self._moves_key = None
		# The text mode: its controls, created the first time, and everything said since the window opened.
		self._text_pane: "TextPane | None" = None
		self._history: list[str] = []
		# F5 was pressed in the field: the focus passes through the window on its way to the squares.
		self.returning_to_squares = False
		# The piece pictures, converted again when the squares change size: one
		# conversion at a time, and only the newest size is kept (see _request_pieces).
		self._pieces: dict[str, wx.Bitmap] = {}
		self._pieces_size = 0
		self._conversions = LatestWins()
		text_spoken_signal.connect(self._on_text_spoken)
		self.Bind(wx.EVT_SIZE, self.onSize, self)
		self.Bind(wx.EVT_PAINT, self.onPaint, self)
		self.Bind(wx.EVT_CLOSE, self.onClose, self)
		self.Bind(wx.EVT_ICONIZE, self.onIconize, self)
		# The virtual chessboard is created the first time the window receives focus (set_focus_to_board).
		self.chessboard: "BaseVirtualChessboard | None" = None
		# Whoever opened the window may want to know when it closes (the plugin,
		# to forget it). Receives this dialog.
		self.on_closed: "Callable[[ChessboardDialog], None] | None" = None
		# Time related stuff
		self.timer = wx.Timer(self)
		self.Bind(wx.EVT_TIMER, self.onChessTimer, id=self.timer.GetId())
		self.notification_records = {
			color: {i: False for i in range(1, TIME_NOTIFICATION_MINUTES + 1)} for color in chess.COLORS
		}

	@classmethod
	def from_game_info(cls, vboard_cls, game_info: GameInfo):
		vboard_kwargs = dict(
			pychess_board=game_info.pychess_board,
			variant=game_info.variant,
			prospective=game_info.prospective,
			time_control=game_info.time_control,
		)
		vboard_kwargs.update(game_info.vboard_kwargs)
		return cls(chessboard_class=vboard_cls, **vboard_kwargs)

	def set_focus_to_board(self):
		ChessboardDialog._last_focused = self
		if self.chessboard is None:
			board = self.chessboard = self.chessboard_class(dialog=self, **self.vboard_kwargs)
			queueHandler.queueFunction(queueHandler.eventQueue, GameSound.start_game.play)
			self.timer.Start(TIME_CHECK_INTERVAL, wx.TIMER_CONTINUOUS)
			self.refresh_board()
			if board.text_mode:
				self.show_text_pane()
		assert self.chessboard is not None
		if self.chessboard.text_mode:
			# The window got the focus itself, from a click on the picture: back to the field.
			if self._text_pane is not None and not self._text_pane.has_focus():
				self._text_pane.entry.SetFocus()
			return
		eventHandler.executeEvent("gainFocus", self.chessboard)

	# -- the text mode ------------------------------------------------------------

	def onIconize(self, event):
		if self._text_pane is not None and self._text_pane.IsShown():
			self._text_pane.window_minimized(event.IsIconized())
		event.Skip()

	def take_opening_mode(self) -> bool:
		"""Whether the board being created opens in the text mode."""
		kept, ChessboardDialog.kept_text_mode = ChessboardDialog.kept_text_mode, None
		return get_open_in_text_mode() if kept is None else kept

	def show_text_pane(self):
		assert self.chessboard is not None, "the board turns its own text mode on"
		if self._text_pane is None:
			board = self.chessboard
			self._text_pane = TextPane(
				self,
				# Queued, so NVDA has finished with the key before the board answers.
				on_text=lambda text: queueHandler.queueFunction(
					queueHandler.eventQueue,
					board.run_text,
					text,
				),
				on_leave_text_mode=board.toggle_text_mode,
				on_escape=board.request_leave,
				get_actions=board.text_mode_actions,
				get_keys=board.text_mode_keys,
			)
			for text in self._history:
				self._text_pane.add_to_history(text)
		self._show_pieces()
		self._text_pane.Show()
		self._place_text_pane()
		self._text_pane.entry.SetFocus()

	def hide_text_pane(self):
		assert self._text_pane is not None, "shown before it is hidden"
		# The window takes the focus first: that is what brings NVDA back to the squares.
		self.returning_to_squares = True
		self.SetFocus()
		self._text_pane.Hide()
		self._place_text_pane()

	def _show_pieces(self):
		if self._text_pane is not None and self.chessboard is not None:
			self._text_pane.show_pieces(pieces_by_side(self.chessboard.board, get_move_notation()))

	def _place_text_pane(self):
		size = self.GetClientSize()
		if self._text_pane is not None and self._text_pane.IsShown():
			top = self._picture_size().height
			self._text_pane.SetSize(0, top, size.width, size.height - top)
			self._text_pane.Layout()
		self._request_pieces()
		self.Refresh(eraseBackground=False)

	def _picture_size(self) -> wx.Size:
		"""The part of the window with the board and the panel: all of it, but for the text mode's controls."""
		client = self.GetClientSize()
		size = wx.Size(client.width, client.height)
		if self._text_pane is None or not self._text_pane.IsShown():
			return size
		pane_height = max(self.FromDIP(wx.Size(0, 170)).height, int(size.height * 0.35))
		return wx.Size(size.width, max(1, size.height - pane_height))

	def onPaint(self, event):
		dc = wx.PaintDC(self)
		size = self._picture_size()
		if self._picture is None:
			dc.SetBackground(wx.Brush(wx.Colour(BACKGROUND)))
			dc.Clear()
			return
		dc.DrawBitmap(
			board_painter.paint(size.width, size.height, self._picture, self._pieces, self._panel),
			0,
			0,
		)

	def onSize(self, event):
		event.Skip()
		self._place_text_pane()

	def board_bitmap(self) -> wx.Bitmap:
		"""The board alone, without the panel, as Control+Shift+S saves it."""
		assert self._picture is not None, "the board is drawn when it gets the focus"
		size = self._picture_size()
		square = Layout.for_size(size.width, size.height).square
		side = math.ceil(square * SQUARES_PER_SIDE)
		return board_painter.paint(side, side, self._picture, self._pieces, None)

	def onClose(self, event):
		event.Skip()
		self.timer.Stop()
		text_spoken_signal.disconnect(self._on_text_spoken)
		if ChessboardDialog._last_focused is self:
			ChessboardDialog._last_focused = None
		if self.chessboard is not None:
			chessboard_closed_signal.send(self.chessboard)
			# The board connected lambdas and bound methods for itself; drop them
			# or the board, its cells and its engine wrapper outlive the window.
			chessboard_signals.disconnect_sender(self.chessboard)
		if self.on_closed is not None:
			self.on_closed(self)

	def onChessTimer(self, event):
		if self.chessboard is None:
			return
		self._refresh_clocks()
		time_control = self.chessboard.time_control
		if self.chessboard.is_game_over:
			time_control.stop()
			self.timer.Stop()
			return
		time_forfeit = time_control.is_time_forfeit()
		if any(time_forfeit.values()):
			losing_color = chess.WHITE if time_forfeit[chess.WHITE] else chess.BLACK
			self.chessboard.game_time_forfeit(losing_color)
			return
		current_player = self.chessboard.board.turn
		# Tenths of the total time still remaining (7 = 70%); the dictionary keys are integers.
		remaining = time_control.percentage_remaining(current_player) // 10
		if self.notification_records[current_player].get(remaining, True):
			return
		self.notification_records[current_player][remaining] = True
		if remaining >= 3:
			sound = GameSound.time_pass
		else:
			sound = GameSound.time_critical
		sound.play()

	# -- the picture ------------------------------------------------------------

	def refresh_board(self):
		"""Redraws the board and the panel from the position as it is now.

		Called on every move and every focus change. Windows paints when NVDA is
		idle, so a burst of arrow presses is drawn once.
		"""
		if self.chessboard is None:
			# The board is still being created; set_focus_to_board draws it.
			return
		self._show_pieces()
		try:
			self._take_picture(self.chessboard)
		except Exception:
			# The picture is an extra: an error in it must not stop the move being played or spoken.
			log.exception("chessStudy: could not draw the board")
			return
		self._request_pieces()
		self.Refresh(eraseBackground=False)

	def _take_picture(self, vboard: "BaseVirtualChessboard"):
		board = vboard.board
		flipped = vboard.is_board_visually_flipped
		picture = BoardPicture.of(board, flipped=flipped, draw_arrow=vboard.visual_arrows)
		if vboard.use_visuals:
			picture = dataclasses.replace(
				picture,
				focus=vboard._focused_cell,
				mark=vboard.focused_mark,
				picked_up=vboard.picked_up_square,
			)
		self._picture = picture
		moves = self._panel.moves
		# Writing the moves replays the game: only when the line changed, not on every arrow.
		moves_key = (board.fen(), tuple(board.move_stack))
		if moves_key != self._moves_key:
			moves = move_rows(board)
			self._moves_key = moves_key
		# Resigned, drawn, lost on time, puzzle solved: the position does not tell it, the title does.
		ended_off_the_board = vboard.is_game_over and any(board.legal_moves)
		self._panel = dataclasses.replace(
			self._panel,
			status=self.GetTitle() if ended_off_the_board else status_line(board),
			moves=moves,
			turn=board.turn,
			flipped=flipped,
			clocks=self._clocks(),
		)

	def SetTitle(self, title):
		super().SetTitle(title)
		# The end of a game is told by the title ("white resigned"): the panel shows it too.
		self.refresh_board()

	def _clocks(self):
		"""Each side's name and time, or None without a clock. Once the game ends the last times stay."""
		assert self.chessboard is not None
		time_control = self.chessboard.time_control
		if isinstance(time_control, NullChessTimeControl):
			return None
		if not time_control.chess_clocks:
			return self._panel.clocks
		remaining = time_control.get_remaining_time()
		return {
			# Translators: The side that plays the white pieces, beside its clock on the board window.
			chess.WHITE: (_("White"), clock_text(remaining[chess.WHITE])),
			# Translators: The side that plays the black pieces, beside its clock on the board window.
			chess.BLACK: (_("Black"), clock_text(remaining[chess.BLACK])),
		}

	def _refresh_clocks(self):
		clocks = self._clocks()
		if clocks != self._panel.clocks:
			self._panel = dataclasses.replace(self._panel, clocks=clocks)
			self.Refresh(eraseBackground=False)

	def _on_text_spoken(self, sender, text):
		if ChessboardDialog._last_focused is self:
			wx.CallAfter(self._show_message, text)

	def _show_message(self, text):
		if not self:
			return
		self._history.append(text)
		if self._text_pane is not None:
			self._text_pane.add_to_history(text)
		self._panel = dataclasses.replace(self._panel, message=text)
		self.Refresh(eraseBackground=False)

	# -- the pieces ---------------------------------------------------------------

	def _request_pieces(self):
		"""Converts the pieces to the size of the squares, unless they already have it.

		Until the conversion ends, the pieces of the former size are stretched.
		"""
		size = self._picture_size()
		square = Layout.for_size(size.width, size.height).square
		if square == self._pieces_size:
			return
		self._pieces_size = square
		job = self._conversions.request(square)
		if job is not None:
			self._start_conversion(job)

	def _start_conversion(self, job):
		generation, square = job
		self._convert_pieces(square).add_done_callback(
			lambda future: self._on_converted(generation, future),
		)

	def _on_converted(self, generation, future):
		next_job = self._conversions.finished()
		if next_job is not None:
			self._start_conversion(next_job)
		# Another size was asked for while this one was converted: it will land next.
		if self._conversions.is_current(generation):
			wx.CallAfter(self._set_pieces, future)

	@call_threaded
	def _convert_pieces(self, square):
		startupinfo = subprocess.STARTUPINFO()
		startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
		return subprocess.run(
			[
				RSVG_CONVERT_EXECUTABLE,
				"-f",
				"png",
				"-w",
				str(square * len(PIECE_SYMBOLS)),
				"-h",
				str(square),
			],
			input=pieces_svg(),
			capture_output=True,
			startupinfo=startupinfo,
		)

	def _set_pieces(self, future):
		if not self:
			# The conversion runs in a thread; the window may have closed in the meantime.
			return
		try:
			result = future.result()
		except (OSError, RuntimeError) as error:
			log.error("chessStudy: could not run the piece picture converter: %s", error)
			return
		if result.returncode != 0:
			# Not an exception: the converter simply returned an error code.
			log.error("chessStudy: failed to convert the piece pictures: %s", result.stderr)
			return
		self._pieces = board_painter.cut_pieces(wx.Image(BytesIO(result.stdout)))
		self.Refresh(eraseBackground=False)
