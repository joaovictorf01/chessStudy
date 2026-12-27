# coding: utf-8
# pyright: basic

# This file is covered by the GNU General Public License.
# See the file COPYING.txt for more details.

"""Board training: questions about the empty board, answered by typing.

Free of NVDA imports. A round asks one question after another, for a number of
questions or for a time, and keeps the score; the window
(`graphical_interface/board_training_dialog.py`) only passes on what is typed
and says what comes back. The time is handed in, so the tests need no clock.
"""

import dataclasses
import random
import re
import typing as t

from .board_geometry import square_color
from .i18n import _, ngettext
from .notation import render_square
from .paths import import_bundled


with import_bundled():
	import chess


SQUARE_COLOR = "squareColor"
KNIGHT_MOVES = "knightMoves"

_SQUARES_TYPED = re.compile(r"(?:[a-h][1-8][\s,;.]*)+")


@dataclasses.dataclass(frozen=True)
class Reply:
	"""What an answer was worth. `correct` is None when it could not be read, and then it does not count."""

	correct: t.Optional[bool]
	text: str


# ---------------------------------------------------------------- color of the square


def light_words() -> tuple[str, ...]:
	# Translators: What can be typed to answer that a square is light, separated by spaces: whole words and their first letters. No word may also be among the ones for dark.
	return tuple(_("light l white w").split())


def dark_words() -> tuple[str, ...]:
	# Translators: What can be typed to answer that a square is dark, separated by spaces: whole words and their first letters. No word may also be among the ones for light.
	return tuple(_("dark d black b").split())


def _ask_color(square: chess.Square, style: str) -> str:
	return render_square(chess.square_name(square), style)


def _judge_color(square: chess.Square, typed: str, style: str) -> Reply:
	word = typed.strip().lower()
	if word in light_words():
		answer = chess.WHITE
	elif word in dark_words():
		answer = chess.BLACK
	else:
		# Translators: Board training, when the answer about the color of a square was not understood. The letters are the ones accepted in this language.
		return Reply(None, _("Type l for light or d for dark."))
	color = square_color(square)
	if answer == color:
		# Translators: Board training: the answer was right. The next question comes after it.
		return Reply(True, _("Right."))
	name = render_square(chess.square_name(square), style)
	if color == chess.WHITE:
		# Translators: Board training: the answer was wrong, {square} is a light square.
		return Reply(False, _("Wrong, {square} is light.").format(square=name))
	# Translators: Board training: the answer was wrong, {square} is a dark square.
	return Reply(False, _("Wrong, {square} is dark.").format(square=name))


# ---------------------------------------------------------------- knight moves


def knight_targets(square: chess.Square) -> frozenset[chess.Square]:
	"""Where a knight alone on the board can go."""
	return frozenset(chess.SquareSet(chess.BB_KNIGHT_ATTACKS[square]))


def read_squares(typed: str) -> t.Optional[frozenset[chess.Square]]:
	"""The squares typed, in any order, with spaces, commas or nothing between them; None if something else is there."""
	text = typed.strip().lower()
	if not _SQUARES_TYPED.fullmatch(text):
		return None
	return frozenset(chess.parse_square(name) for name in re.findall(r"[a-h][1-8]", text))


def _names(squares: t.Iterable[chess.Square], style: str) -> str:
	return ", ".join(render_square(name, style) for name in sorted(map(chess.square_name, squares)))


def _ask_knight(square: chess.Square, style: str) -> str:
	# Translators: Board training question: which squares a knight on {square} can go to.
	return _("Knight on {square}: where can it go?").format(
		square=render_square(chess.square_name(square), style),
	)


def _judge_knight(square: chess.Square, typed: str, style: str) -> Reply:
	answer = read_squares(typed)
	if answer is None:
		# Translators: Board training, when the squares typed for the knight could not be read.
		return Reply(None, _("Type the squares with a space between them, such as f3 h3 e2."))
	targets = knight_targets(square)
	if answer == targets:
		# Translators: Board training: the answer was right. The next question comes after it.
		return Reply(True, _("Right."))
	sentences = [
		# Translators: Board training: how many of the knight's squares were found, e.g. "2 of 3 right.".
		_("{found} of {total} right.").format(found=len(answer & targets), total=len(targets)),
	]
	if missing := targets - answer:
		# Translators: Board training: the knight's squares left out of the answer.
		sentences.append(_("Missing: {squares}.").format(squares=_names(missing, style)))
	if extra := answer - targets:
		# Translators: Board training: squares in the answer the knight does not reach.
		sentences.append(_("The knight does not go to: {squares}.").format(squares=_names(extra, style)))
	return Reply(False, " ".join(sentences))


# ---------------------------------------------------------------- the exercises


@dataclasses.dataclass(frozen=True)
class Exercise:
	exercise_id: str
	name: str
	# What is typed, said once when the window opens.
	instruction: str
	ask: t.Callable[[chess.Square, str], str]
	judge: t.Callable[[chess.Square, str, str], Reply]


def exercises() -> tuple[Exercise, ...]:
	# A function, not a constant, so the translation is resolved when the window opens.
	return (
		Exercise(
			SQUARE_COLOR,
			# Translators: Name of a board training exercise: is this square light or dark?
			_("Color of the square"),
			# Translators: Said when the exercise opens. The letters are the ones accepted in this language.
			_("Is the square light or dark? Type l or d and press Enter."),
			_ask_color,
			_judge_color,
		),
		Exercise(
			KNIGHT_MOVES,
			# Translators: Name of a board training exercise: which squares does the knight reach?
			_("Knight moves"),
			# Translators: Said when the exercise opens.
			_("Type every square the knight can go to, in any order, and press Enter."),
			_ask_knight,
			_judge_knight,
		),
	)


@dataclasses.dataclass(frozen=True)
class RoundLength:
	"""How long a round is: a number of questions or a number of minutes, never both."""

	questions: t.Optional[int] = None
	minutes: t.Optional[int] = None

	@property
	def length_id(self) -> str:
		"""How the history names it: a record is only compared with rounds of the same length."""
		return f"questions{self.questions}" if self.questions is not None else f"minutes{self.minutes}"

	@property
	def label(self) -> str:
		if self.questions is not None:
			return ngettext(
				# Translators: Length of a board training round.
				"{count} question",
				"{count} questions",
				self.questions,
			).format(count=self.questions)
		assert self.minutes is not None, "a round has a number of questions or of minutes"
		return ngettext(
			# Translators: Length of a board training round.
			"{count} minute",
			"{count} minutes",
			self.minutes,
		).format(count=self.minutes)


ROUND_LENGTHS = (
	RoundLength(questions=10),
	RoundLength(questions=20),
	RoundLength(questions=40),
	RoundLength(minutes=1),
	RoundLength(minutes=3),
	RoundLength(minutes=5),
)


@dataclasses.dataclass(frozen=True)
class Score:
	"""What a finished round was worth."""

	answered: int
	correct: int
	elapsed_ms: int

	def beats(self, other: "Score", length: RoundLength) -> bool:
		return self._rank(length) > other._rank(length)

	def _rank(self, length: RoundLength) -> tuple[int, int]:
		"""Right answers first; then the time, or in a timed round, where it is always the same, fewer mistakes."""
		if length.questions is not None:
			return (self.correct, -self.elapsed_ms)
		return (self.correct, self.correct - self.answered)

	def text(self, length: RoundLength) -> str:
		if length.questions is not None:
			# Translators: A board training record in a round by questions, put into other sentences, e.g. "9 of 10, 2.4 seconds per question".
			return _("{correct} of {total}, {seconds} seconds per question").format(
				correct=self.correct,
				total=self.answered,
				seconds=f"{self.elapsed_ms / 1000 / self.answered:.1f}",
			)
		# Translators: A board training record in a round by time, put into other sentences, e.g. "25 right, 2 wrong".
		return _("{correct} right, {wrong} wrong").format(
			correct=self.correct,
			wrong=self.answered - self.correct,
		)


def best_score(scores: t.Iterable[Score], length: RoundLength) -> t.Optional[Score]:
	return max(scores, key=lambda score: score._rank(length), default=None)


def record_before_round(record: t.Optional[Score], length: RoundLength) -> str:
	if record is None:
		# Translators: Said before a board training round of a length never finished before.
		return _("No record yet for this round.")
	# Translators: Said before a board training round; {record} is e.g. "9 of 10, 2.4 seconds per question".
	return _("Your record: {record}.").format(record=record.text(length))


def record_after_round(score: Score, record: t.Optional[Score], length: RoundLength) -> str:
	"""`record` is the one from before this round."""
	if record is None:
		# Translators: Said at the end of the first board training round of its exercise and length.
		return _("This is your first record.")
	if score.beats(record, length):
		# Translators: Said at the end of a board training round that beat the record; {record} is the old one.
		return _("New record! The previous one was {record}.").format(record=record.text(length))
	# Translators: Said at the end of a board training round that did not beat the record.
	return _("Your record is still {record}.").format(record=record.text(length))


class TrainingRound:
	"""One round: the question on the table, the score and the time spent.

	A timed round never cuts who is typing: the question on the table when the
	time runs out is the last one, and its answer counts.
	"""

	def __init__(
		self,
		exercise: Exercise,
		length: RoundLength,
		style: str,
		now: float,
		rng: t.Optional[random.Random] = None,
	):
		self.exercise = exercise
		self.length = length
		self.style = style
		self.answered = 0
		self.correct = 0
		self.missed: list[chess.Square] = []
		self._rng = rng or random.Random()
		self._started = now
		self._last_answer = now
		self._deck: list[chess.Square] = []
		self.square = self._draw()

	def _draw(self) -> chess.Square:
		"""The next square: all 64 come before any repeats, and never the same one twice in a row."""
		if not self._deck:
			self._deck = list(chess.SQUARES)
			self._rng.shuffle(self._deck)
			if self._deck[-1] == getattr(self, "square", None):
				self._deck[0], self._deck[-1] = self._deck[-1], self._deck[0]
		return self._deck.pop()

	@property
	def question(self) -> str:
		return self.exercise.ask(self.square, self.style)

	@property
	def elapsed_ms(self) -> int:
		"""From the first question to the last answer: a question left without one does not count."""
		return round((self._last_answer - self._started) * 1000)

	@property
	def finished(self) -> bool:
		if self.length.questions is not None:
			return self.answered >= self.length.questions
		assert self.length.minutes is not None, "a round has a number of questions or of minutes"
		return self._last_answer - self._started >= self.length.minutes * 60

	def answer(self, typed: str, now: float) -> Reply:
		assert not self.finished, "a finished round takes no answers"
		reply = self.exercise.judge(self.square, typed, self.style)
		if reply.correct is None:
			return reply
		self.answered += 1
		self._last_answer = now
		if reply.correct:
			self.correct += 1
		elif self.square not in self.missed:
			self.missed.append(self.square)
		if not self.finished:
			self.square = self._draw()
		return reply

	@property
	def score(self) -> Score:
		return Score(self.answered, self.correct, self.elapsed_ms)

	def summary(self) -> str:
		"""The end of the round: the score, the average time and the squares missed."""
		assert self.answered, "a round without answers has no summary"
		sentences = [
			# Translators: End of a board training round, e.g. "18 of 20 right, 2.4 seconds per question on average.".
			_("{correct} of {total} right, {seconds} seconds per question on average.").format(
				correct=self.correct,
				total=self.answered,
				seconds=f"{self.elapsed_ms / 1000 / self.answered:.1f}",
			),
		]
		if self.missed:
			# Translators: End of a board training round: the squares whose question was missed.
			sentences.append(_("Missed: {squares}.").format(squares=_names(self.missed, self.style)))
		return " ".join(sentences)
