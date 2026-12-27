# This file is covered by the GNU General Public License.
# See the file COPYING.txt for more details.

"""Board training: what each answer is worth, how a round ends, and what is kept of it."""

import contextlib
import random
import sqlite3
import tempfile
import unittest
from pathlib import Path

import chess
import polib

from chessStudy import board_training as training
from chessStudy import board_training_log

LOCALE = Path(__file__).resolve().parents[3] / "addon" / "locale"
COLOR, KNIGHT = training.exercises()


def judge(exercise, square, typed, style="san"):
	return exercise.judge(chess.parse_square(square), typed, style)


def right_answer(round_):
	return "l" if training.square_color(round_.square) else "d"


class SquareColorTest(unittest.TestCase):
	def test_words_and_letters_in_any_case(self):
		for typed in ("l", "L", " light ", "white", "w"):
			self.assertTrue(judge(COLOR, "f5", typed).correct, typed)
		for typed in ("d", "Dark", "black", "b"):
			self.assertTrue(judge(COLOR, "a1", typed).correct, typed)

	def test_a_wrong_answer_says_the_color_in_the_notation_style(self):
		reply = judge(COLOR, "f5", "d", style="anna")
		self.assertEqual((reply.correct, reply.text), (False, "Wrong, felix 5 is light."))
		self.assertEqual(judge(COLOR, "a1", "l").text, "Wrong, a1 is dark.")

	def test_anything_else_does_not_count(self):
		self.assertIsNone(judge(COLOR, "f5", "f5").correct)

	def test_no_language_uses_a_word_for_both_colors(self):
		for path in LOCALE.glob("*/LC_MESSAGES/nvda.po"):
			catalog = polib.pofile(str(path))
			light, dark = (
				set(catalog.find(msgid).msgstr.split()) for msgid in ("light l white w", "dark d black b")
			)
			self.assertTrue(light and dark, path)
			self.assertEqual(light & dark, set(), path)


class KnightMovesTest(unittest.TestCase):
	def test_every_square_in_any_order_and_with_any_separator(self):
		for typed in ("f3 h3 e2", "E2, H3, F3", "e2h3f3", "f3 h3 e2 e2"):
			self.assertTrue(judge(KNIGHT, "g1", typed).correct, typed)

	def test_says_what_is_missing_and_what_is_extra(self):
		reply = judge(KNIGHT, "g1", "f3 g3")
		self.assertFalse(reply.correct)
		self.assertEqual(reply.text, "1 of 3 right. Missing: e2, h3. The knight does not go to: g3.")

	def test_what_is_not_a_square_does_not_count(self):
		for typed in ("f3 h9", "nf3", "f"):
			self.assertIsNone(judge(KNIGHT, "g1", typed).correct, typed)


class TrainingRoundTest(unittest.TestCase):
	def _round(self, **length):
		return training.TrainingRound(COLOR, training.RoundLength(**length), "san", 100.0, random.Random(1))

	def test_ends_at_the_number_of_questions_with_score_and_average(self):
		round_ = self._round(questions=2)
		round_.answer(right_answer(round_), 101.0)
		missed = chess.square_name(round_.square)
		round_.answer("d" if right_answer(round_) == "l" else "l", 105.0)
		self.assertTrue(round_.finished)
		self.assertEqual(
			round_.summary(),
			f"1 of 2 right, 2.5 seconds per question on average. Missed: {missed}.",
		)

	def test_an_unread_answer_keeps_the_question(self):
		round_ = self._round(questions=2)
		square = round_.square
		self.assertIsNone(round_.answer("?", 101.0).correct)
		self.assertEqual((round_.square, round_.answered), (square, 0))

	def test_a_timed_round_takes_the_answer_that_crosses_the_limit(self):
		round_ = self._round(minutes=1)
		round_.answer(right_answer(round_), 159.0)
		self.assertFalse(round_.finished)
		round_.answer(right_answer(round_), 163.0)
		self.assertTrue(round_.finished)
		self.assertEqual((round_.answered, round_.correct), (2, 2))

	def test_all_squares_come_before_a_repeat_and_never_twice_in_a_row(self):
		for seed in range(200):
			round_ = training.TrainingRound(
				COLOR,
				training.RoundLength(questions=70),
				"san",
				0.0,
				random.Random(seed),
			)
			squares = []
			while not round_.finished:
				squares.append(round_.square)
				round_.answer("l", 1.0)
			self.assertEqual(len(set(squares[:64])), 64)
			self.assertTrue(all(a != b for a, b in zip(squares, squares[1:])))


class RecordTest(unittest.TestCase):
	TEN = training.RoundLength(questions=10)
	MINUTE = training.RoundLength(minutes=1)

	def test_by_questions_more_right_wins_and_then_the_faster(self):
		record = training.Score(10, 9, 30000)
		self.assertTrue(training.Score(10, 10, 90000).beats(record, self.TEN))
		self.assertTrue(training.Score(10, 9, 29000).beats(record, self.TEN))
		self.assertFalse(training.Score(10, 9, 30000).beats(record, self.TEN))
		self.assertFalse(training.Score(10, 8, 5000).beats(record, self.TEN))

	def test_by_time_more_right_wins_and_then_fewer_mistakes(self):
		record = training.Score(27, 25, 61000)
		self.assertTrue(training.Score(30, 26, 62000).beats(record, self.MINUTE))
		self.assertTrue(training.Score(26, 25, 63000).beats(record, self.MINUTE))
		self.assertFalse(training.Score(27, 25, 60000).beats(record, self.MINUTE))

	def test_what_is_said_before_and_after(self):
		record = training.Score(10, 9, 24000)
		self.assertEqual(
			training.record_before_round(record, self.TEN),
			"Your record: 9 of 10, 2.4 seconds per question.",
		)
		self.assertEqual(training.record_before_round(None, self.TEN), "No record yet for this round.")
		self.assertEqual(training.record_after_round(record, None, self.TEN), "This is your first record.")
		self.assertEqual(
			training.record_after_round(training.Score(10, 10, 24000), record, self.TEN),
			"New record! The previous one was 9 of 10, 2.4 seconds per question.",
		)
		self.assertEqual(
			training.record_after_round(training.Score(20, 15, 1), training.Score(27, 25, 1), self.MINUTE),
			"Your record is still 25 right, 2 wrong.",
		)


class BoardTrainingLogTest(unittest.TestCase):
	def setUp(self):
		directory = tempfile.TemporaryDirectory()
		self.addCleanup(directory.cleanup)
		self.path = Path(directory.name) / "new" / "tactic.db"

	def _record(self, score, exercise="knightMoves", length=RecordTest.TEN, finished=True):
		board_training_log.record(exercise, length, score, finished=finished, history_path=self.path)

	def test_the_record_is_of_the_same_exercise_and_length_and_of_a_finished_round(self):
		self.assertIsNone(board_training_log.best("knightMoves", RecordTest.TEN, history_path=self.path))
		best = training.Score(10, 9, 5000)
		self._record(training.Score(10, 8, 1000))
		self._record(best)
		self._record(training.Score(9, 9, 100), finished=False)
		self._record(training.Score(10, 10, 100), exercise="squareColor")
		self._record(training.Score(20, 20, 100), length=training.RoundLength(questions=20))
		self.assertEqual(
			board_training_log.best("knightMoves", RecordTest.TEN, history_path=self.path),
			best,
		)

	def test_a_table_from_before_the_records_gains_the_columns(self):
		self.path.parent.mkdir()
		with contextlib.closing(sqlite3.connect(self.path)) as connection:
			connection.execute(
				"CREATE TABLE board_training_rounds (id INTEGER PRIMARY KEY, exercise_id TEXT NOT NULL,"
				" answered INTEGER NOT NULL, correct INTEGER NOT NULL, elapsed_ms INTEGER NOT NULL,"
				" created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)",
			)
			connection.execute(
				"INSERT INTO board_training_rounds (exercise_id, answered, correct, elapsed_ms)"
				" VALUES ('knightMoves', 10, 10, 1)",
			)
			connection.commit()
		self.assertIsNone(board_training_log.best("knightMoves", RecordTest.TEN, history_path=self.path))
		self._record(training.Score(10, 7, 9000))
		self.assertEqual(
			board_training_log.best("knightMoves", RecordTest.TEN, history_path=self.path),
			training.Score(10, 7, 9000),
		)


if __name__ == "__main__":
	unittest.main()
