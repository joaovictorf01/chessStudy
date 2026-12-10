# coding: utf-8
# pyright: basic

# This file is covered by the GNU General Public License.
# See the file COPYING.txt for more details.

"""Draws a `BoardPicture` and the panel beside it with wx. Main thread only."""

import math

import wx

from . import board_picture as bp
from .board_picture import BoardPicture, Layout, Mark, PanelContent
from .paths import import_bundled


with import_bundled():
	import chess


def cut_pieces(strip: wx.Image) -> dict[str, wx.Bitmap]:
	"""The picture of `pieces_svg` as one bitmap per piece."""
	size = strip.GetHeight()
	return {
		symbol: wx.Bitmap(strip.GetSubImage(wx.Rect(index * size, 0, size, size)))
		for index, symbol in enumerate(bp.PIECE_SYMBOLS)
	}


def paint(
	width: int,
	height: int,
	picture: BoardPicture,
	pieces: dict[str, wx.Bitmap],
	panel: PanelContent | None,
) -> wx.Bitmap:
	"""The whole window as a bitmap; without `panel`, only the board."""
	bitmap = wx.Bitmap(max(1, width), max(1, height))
	dc = wx.MemoryDC(bitmap)
	dc.SetBackground(wx.Brush(wx.Colour(bp.BACKGROUND)))
	dc.Clear()
	gc = wx.GraphicsContext.Create(dc)
	layout = Layout.for_size(width, height, with_panel=panel is not None)
	_Painter(gc, layout, picture).board(pieces)
	if panel is not None and layout.panel is not None:
		_PanelPainter(gc, layout).draw(panel)
	del gc
	dc.SelectObject(wx.NullBitmap)
	return bitmap


def _no_pen() -> wx.Pen:
	return wx.Pen(wx.Colour(bp.HALO), 1, wx.PENSTYLE_TRANSPARENT)


def _font(pixels: float, bold: bool = False) -> wx.Font:
	info = wx.FontInfo(wx.Size(0, max(8, round(pixels)))).FaceName("Segoe UI")
	return wx.Font(info.Bold() if bold else info)


class _Painter:
	def __init__(self, gc, layout: Layout, picture: BoardPicture):
		self.gc = gc
		self.layout = layout
		self.picture = picture
		self.size = layout.square

	def board(self, pieces: dict[str, wx.Bitmap]) -> None:
		picture = self.picture
		self._squares()
		self._coordinates()
		if picture.check is not None:
			self._check(picture.check)
		# Under the pieces, so it never hides one.
		move = picture.last_move
		if picture.draw_arrow and move is not None and move.from_square != move.to_square:
			self._arrow(move)
		for square, symbol in picture.pieces.items():
			if symbol in pieces:
				self.gc.DrawBitmap(pieces[symbol], *self._origin(square), self.size, self.size)
		if picture.picked_up is not None and picture.picked_up != picture.focus:
			self._frame(picture.picked_up, Mark.PICKED_UP)
		if picture.focus is not None:
			self._frame(picture.focus, picture.mark)

	def _origin(self, square):
		return self.layout.origin(square, self.picture.flipped)

	def _squares(self):
		# Squares are whole pixels: without antialiasing no seam shows between them.
		self.gc.SetAntialiasMode(wx.ANTIALIAS_NONE)
		self.gc.SetPen(_no_pen())
		for square in chess.SQUARES:
			self.gc.SetBrush(wx.Brush(wx.Colour(self.picture.square_color(square))))
			self.gc.DrawRectangle(*self._origin(square), self.size, self.size)
		self.gc.SetAntialiasMode(wx.ANTIALIAS_DEFAULT)

	def _coordinates(self):
		layout = self.layout
		self.gc.SetFont(_font(self.size * 0.3, bold=True), wx.Colour(bp.TEXT))
		bottom = layout.top + 8 * self.size
		for index in range(8):
			shown = 7 - index if self.picture.flipped else index
			for text, x, y in (
				(
					chess.FILE_NAMES[shown],
					layout.left + (index + 0.5) * self.size,
					bottom + layout.margin / 2,
				),
				(
					chess.RANK_NAMES[shown],
					layout.left - layout.margin / 2,
					bottom - (index + 0.5) * self.size,
				),
			):
				width, height = self.gc.GetTextExtent(text)
				self.gc.DrawText(text, x - width / 2, y - height / 2)

	def _check(self, square):
		x, y = self.layout.center(square, self.picture.flipped)
		radius = self.size / 2
		color = wx.Colour(bp.CHECK)
		stops = wx.GraphicsGradientStops(color, wx.Colour(color.Red(), color.Green(), color.Blue(), 0))
		stops.Add(color, 0.55)
		self.gc.SetPen(_no_pen())
		self.gc.SetBrush(self.gc.CreateRadialGradientBrush(x, y, x, y, radius, stops))
		self.gc.DrawEllipse(x - radius, y - radius, self.size, self.size)

	def _arrow(self, move):
		x1, y1 = self.layout.center(move.from_square, self.picture.flipped)
		x2, y2 = self.layout.center(move.to_square, self.picture.flipped)
		length = math.hypot(x2 - x1, y2 - y1)
		dx, dy = (x2 - x1) / length, (y2 - y1) / length
		# The tip stops short of the center, where the piece stands.
		x2, y2 = x2 - dx * self.size * 0.4, y2 - dy * self.size * 0.4
		head, half = self.size * 0.3, self.size * 0.17
		neck_x, neck_y = x2 - dx * head, y2 - dy * head
		color = wx.Colour(bp.ARROW)
		pen = wx.Pen(color, max(2, round(self.size * 0.09)))
		pen.SetCap(wx.CAP_BUTT)
		self.gc.SetPen(pen)
		self.gc.StrokeLine(x1, y1, neck_x + dx, neck_y + dy)
		path = self.gc.CreatePath()
		path.MoveToPoint(x2, y2)
		path.AddLineToPoint(neck_x - dy * half, neck_y + dx * half)
		path.AddLineToPoint(neck_x + dy * half, neck_y - dx * half)
		path.CloseSubpath()
		self.gc.SetBrush(wx.Brush(color))
		self.gc.FillPath(path)

	def _frame(self, square, mark: Mark):
		x, y = self._origin(square)
		line = max(2, round(self.size * 0.06))
		halo = max(1, round(self.size * 0.03))
		self.gc.SetBrush(wx.Brush(wx.Colour(bp.HALO), wx.BRUSHSTYLE_TRANSPARENT))
		for color, width, inset in (
			(bp.MARK_COLORS[mark], line, line / 2),
			(bp.HALO, halo, line + halo / 2),
		):
			pen = wx.Pen(wx.Colour(color), width)
			pen.SetJoin(wx.JOIN_MITER)
			self.gc.SetPen(pen)
			self.gc.DrawRectangle(x + inset, y + inset, self.size - 2 * inset, self.size - 2 * inset)
		if mark is not Mark.FOCUS:
			self._symbol(x, y, mark)

	def _symbol(self, x, y, mark: Mark):
		"""A disc in the top right corner with a check mark (legal), a cross (illegal) or an arrow up (picked up)."""
		radius = self.size * 0.17
		x, y = x + self.size - radius * 1.15, y + radius * 1.15
		self.gc.SetPen(wx.Pen(wx.Colour(bp.HALO), max(1, round(self.size * 0.03))))
		self.gc.SetBrush(wx.Brush(wx.Colour(bp.MARK_COLORS[mark])))
		self.gc.DrawEllipse(x - radius, y - radius, 2 * radius, 2 * radius)
		self.gc.SetPen(wx.Pen(wx.Colour(bp.HALO), max(2, round(self.size * 0.05))))
		arm = radius * 0.42
		if mark is Mark.ILLEGAL:
			self.gc.StrokeLine(x - arm, y - arm, x + arm, y + arm)
			self.gc.StrokeLine(x - arm, y + arm, x + arm, y - arm)
		elif mark is Mark.PICKED_UP:
			self.gc.StrokeLine(x, y + arm * 1.2, x, y - arm)
			self.gc.StrokeLines([(x - arm, y), (x, y - arm * 1.1), (x + arm, y)])
		else:
			self.gc.StrokeLines([(x - arm * 1.2, y), (x - arm * 0.2, y + arm), (x + arm * 1.2, y - arm)])


class _PanelPainter:
	def __init__(self, gc, layout: Layout):
		assert layout.panel is not None
		self.gc = gc
		self.x, self.y, self.width, self.height = layout.panel
		# Tied to the board, so it grows with the window, but the panel's width limits it.
		self.text_size = max(13, min(layout.square * 0.3, self.width / 13))

	def draw(self, panel: PanelContent) -> None:
		top, bottom = self.y, self.y + self.height
		if panel.clocks is not None:
			upper = chess.WHITE if panel.flipped else chess.BLACK
			height = self.text_size * 2.4
			self._clock(panel, upper, top, height)
			self._clock(panel, not upper, bottom - height, height)
			top += height + self.text_size * 0.7
			bottom -= height + self.text_size * 0.7
		top = self._text(panel.status, top, 3, self.text_size * 1.15, bold=True) + self.text_size * 0.5
		if panel.message:
			line = self._line_height(self.text_size)
			max_lines = max(1, int((bottom - top) * 0.45 / line))
			count = len(self._wrapped(panel.message, max_lines, self.text_size))
			message_top = bottom - count * line
			self._text(panel.message, message_top, max_lines, self.text_size)
			bottom = message_top - self.text_size * 0.6
			self.gc.SetPen(wx.Pen(wx.Colour(bp.SEPARATOR), 1))
			self.gc.StrokeLine(self.x, bottom, self.x + self.width, bottom)
			bottom -= self.text_size * 0.5
		self._moves(panel.moves, top, bottom)

	def _line_height(self, size: float) -> float:
		return size * 1.4

	def _wrapped(self, text: str, max_lines: int, size: float, bold: bool = False) -> list[str]:
		self.gc.SetFont(_font(size, bold), wx.Colour(bp.TEXT))
		return bp.wrap_text(text, self.width, max_lines, lambda part: self.gc.GetTextExtent(part)[0])

	def _text(self, text: str, top: float, max_lines: int, size: float, bold: bool = False) -> float:
		"""Writes `text` and returns where it ends."""
		for line in self._wrapped(text, max_lines, size, bold):
			self.gc.DrawText(line, self.x, top)
			top += self._line_height(size)
		return top

	def _clock(self, panel: PanelContent, color: chess.Color, top: float, height: float) -> None:
		assert panel.clocks is not None
		name, time = panel.clocks[color]
		active = panel.turn == color
		self.gc.SetPen(wx.Pen(wx.Colour(bp.MUTED_TEXT), 1))
		self.gc.SetBrush(wx.Brush(wx.Colour(bp.ACTIVE_BACKGROUND if active else bp.BACKGROUND)))
		self.gc.DrawRoundedRectangle(self.x, top, self.width - 1, height - 1, self.text_size * 0.3)
		foreground = wx.Colour(bp.ACTIVE_TEXT if active else bp.TEXT)
		padding = self.text_size * 0.6
		self.gc.SetFont(_font(self.text_size, bold=active), foreground)
		_width, text_height = self.gc.GetTextExtent(name)
		self.gc.DrawText(name, self.x + padding, top + (height - text_height) / 2)
		self.gc.SetFont(_font(self.text_size * 1.5, bold=True), foreground)
		text_width, text_height = self.gc.GetTextExtent(time)
		self.gc.DrawText(time, self.x + self.width - padding - text_width, top + (height - text_height) / 2)

	def _moves(self, rows, top: float, bottom: float) -> None:
		line = self._line_height(self.text_size)
		visible = max(0, int((bottom - top) / line))
		if not visible:
			return
		columns = (self.x, self.x + self.width * 0.2, self.x + self.width * 0.6)
		for row in rows[-visible:]:
			self.gc.SetFont(_font(self.text_size), wx.Colour(bp.MUTED_TEXT))
			self.gc.DrawText(f"{row.number}.", columns[0], top)
			last = row is rows[-1]
			self._move(row.white or "…", columns[1], top, last and not row.black)
			self._move(row.black, columns[2], top, last and bool(row.black))
			top += line

	def _move(self, text: str, x: float, top: float, current: bool) -> None:
		if not text:
			return
		self.gc.SetFont(
			_font(self.text_size, bold=current),
			wx.Colour(bp.ACTIVE_TEXT if current else bp.TEXT),
		)
		if current:
			width, height = self.gc.GetTextExtent(text)
			padding = self.text_size * 0.3
			self.gc.SetPen(_no_pen())
			self.gc.SetBrush(wx.Brush(wx.Colour(bp.ACTIVE_BACKGROUND)))
			self.gc.DrawRoundedRectangle(x - padding, top, width + 2 * padding, height, padding)
		self.gc.DrawText(text, x, top)
