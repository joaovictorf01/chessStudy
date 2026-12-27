# coding: utf-8
# pyright: basic

# This file is covered by the GNU General Public License.
# See the file COPYING.txt for more details.

"""Board training: the dialog that chooses the exercise, and the window of the round.

The round is a field and a history, like the text mode of the boards: the
question is spoken, the answer is typed, and the correction and the next
question come together in one message. Enter starts each round, so the time
that counts for the record never includes the instruction being read.
"""

import time

import gui
import ui
import wx
from gui import guiHelper
from logHandler import log

from .. import board_training_log
from ..addon_config import get_move_notation
from ..board_training import (
	ROUND_LENGTHS,
	Exercise,
	RoundLength,
	TrainingRound,
	exercises,
	record_after_round,
	record_before_round,
)
from ..i18n import _
from ..sounds import GameSound


# Time for NVDA to say the window and the field before the instruction.
OPENING_SPEECH_DELAY_MS = 400


class BoardTrainingDialog(gui.SettingsDialog):
	# Translators: Title of the board training dialog.
	title = _("Board Training")

	def __init__(self, *args, callback, **kwargs):
		self.callback = callback
		self._exercises = exercises()
		super().__init__(*args, **kwargs)

	def makeSettings(self, sizer):
		helper = guiHelper.BoxSizerHelper(self, sizer=sizer)
		self.exerciseChoice = helper.addLabeledControl(
			# Translators: Label of the list of board training exercises.
			_("&Exercise"),
			wx.Choice,
			choices=[exercise.name for exercise in self._exercises],
		)
		self.exerciseChoice.SetSelection(0)
		self.lengthChoice = helper.addLabeledControl(
			# Translators: Label of the list with how long a board training round is: questions or minutes.
			_("&Length of the round"),
			wx.Choice,
			choices=[length.label for length in ROUND_LENGTHS],
		)
		self.lengthChoice.SetSelection(0)

	def postInit(self):
		self.exerciseChoice.SetFocus()

	def onOk(self, event):
		exercise = self._exercises[self.exerciseChoice.GetSelection()]
		self.callback(exercise, ROUND_LENGTHS[self.lengthChoice.GetSelection()])
		super().onOk(event)


class BoardTrainingRoundDialog(wx.Dialog):
	def __init__(self, parent, exercise: Exercise, length: RoundLength):
		super().__init__(parent, title=exercise.name)
		self._exercise = exercise
		self._length = length
		sizer = wx.BoxSizer(wx.VERTICAL)
		helper = guiHelper.BoxSizerHelper(self, wx.VERTICAL)
		self.entry = helper.addLabeledControl(
			# Translators: Label of the field where the answers of the board training are typed.
			_("Answer:"),
			wx.TextCtrl,
			style=wx.TE_PROCESS_ENTER,
		)
		self.history = helper.addLabeledControl(
			# Translators: Label of the read-only text with the questions and corrections of the board training round.
			_("History:"),
			wx.TextCtrl,
			style=wx.TE_MULTILINE | wx.TE_READONLY,
			size=self.FromDIP(wx.Size(480, 240)),
		)
		close_button = wx.Button(self, wx.ID_CLOSE)
		helper.addItem(close_button)
		sizer.Add(helper.sizer, border=guiHelper.BORDER_FOR_DIALOGS, flag=wx.ALL | wx.EXPAND)
		self.SetSizerAndFit(sizer)
		self.CentreOnScreen()
		# Escape and the title bar's close go through the same button.
		self.SetEscapeId(wx.ID_CLOSE)
		self.entry.Bind(wx.EVT_TEXT_ENTER, self._on_enter)
		close_button.Bind(wx.EVT_BUTTON, self._on_close)
		self.entry.SetFocus()
		# None until Enter starts the first round; a finished one stays until the next.
		self._round: TrainingRound | None = None
		wx.CallLater(OPENING_SPEECH_DELAY_MS, self._say_opening)

	def _say_opening(self):
		if not self:
			return
		texts = [self._exercise.instruction]
		try:
			record = board_training_log.best(self._exercise.exercise_id, self._length)
		except Exception as error:
			log.warning("chessStudy: could not read the board training record: %s", error)
		else:
			texts.append(record_before_round(record, self._length))
		# Translators: Said when the board training window opens, after the instruction and the record.
		self._say(*texts, _("Press Enter to start."))

	def _say(self, *texts: str):
		"""Speaks the texts as one message and writes each on a line of the history."""
		ui.message(" ".join(texts))
		if not self.history.IsEmpty():
			self.history.AppendText("\n")
		start = self.history.GetLastPosition()
		self.history.AppendText("\n".join(texts))
		# Tab to the history lands on the newest entry.
		self.history.SetInsertionPoint(start)

	def _on_enter(self, event):
		typed = self.entry.GetValue()
		self.entry.Clear()
		training = self._round
		if training is None or training.finished:
			self._round = TrainingRound(self._exercise, self._length, get_move_notation(), time.monotonic())
			self._say(self._round.question)
			return
		if not typed.strip():
			# Enter alone: the question again.
			ui.message(training.question)
			return
		reply = training.answer(typed, time.monotonic())
		if reply.correct is None:
			ui.message(f"{reply.text} {training.question}")
			return
		(GameSound.drop_piece if reply.correct else GameSound.invalid).play()
		if not training.finished:
			self._say(f"{typed.strip()}: {reply.text}", training.question)
			return
		self._say(
			f"{typed.strip()}: {reply.text}",
			training.summary(),
			*self._finish(training),
			# Translators: Said at the end of a board training round.
			_("Enter starts another round, Escape closes."),
		)

	def _finish(self, training: TrainingRound) -> list[str]:
		"""Records the finished round; what to say about the record, or nothing if the history failed."""
		try:
			# Read before this round goes in: it is what the round is compared with.
			record = board_training_log.best(self._exercise.exercise_id, self._length)
		except Exception as error:
			log.warning("chessStudy: could not read the board training record: %s", error)
			return []
		self._record(training)
		return [record_after_round(training.score, record, self._length)]

	def _record(self, training: TrainingRound):
		try:
			board_training_log.record(
				self._exercise.exercise_id,
				self._length,
				training.score,
				finished=training.finished,
			)
		except Exception as error:
			log.warning("chessStudy: could not record the board training round: %s", error)

	def _on_close(self, event):
		# A round left halfway was study too; a finished one is already recorded.
		training = self._round
		if training is not None and training.answered and not training.finished:
			self._record(training)
		self.EndModal(wx.ID_CLOSE)
