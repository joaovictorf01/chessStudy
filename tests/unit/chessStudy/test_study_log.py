# This file is covered by the GNU General Public License.
# See the file COPYING.txt for more details.

"""My Study: the per-day summary and the lesson map, read from the history."""

import datetime
import tempfile
import unittest
from pathlib import Path

from chessStudy import board_training_log, study_log
from chessStudy.endgame import log
from chessStudy.tactic.db import load_store


class TestStudyLog(unittest.TestCase):
	def setUp(self):
		self.directory = tempfile.TemporaryDirectory()
		path = Path(self.directory.name) / "tactic.db"
		self.connection = log.open_log(path)
		# The tactics table, created the same way the real history creates it.
		self.connection.executescript(load_store().SCHEMA)

	def tearDown(self):
		self.connection.close()
		self.directory.cleanup()

	def _tactic(self, when: str, solved: bool, ms: int):
		self.connection.execute(
			"INSERT INTO attempts (puzzle_id, solved, mistakes, hints_used, elapsed_ms, created_at)"
			" VALUES ('x', ?, 0, 0, ?, ?)",
			(int(solved), ms, when),
		)
		self.connection.commit()

	def _endgame(
		self,
		when: str,
		position_id: str,
		held: bool,
		ms: int = 60000,
		correct=True,
		outcome="checkmate",
	):
		self.connection.execute(
			"INSERT INTO endgame_attempts (lesson_id, position_id, answer_correct, kept_result, moves, elapsed_ms,"
			" outcome, created_at) VALUES ('kingAndOpposition', ?, ?, ?, 8, ?, ?, ?)",
			(position_id, int(correct), int(held), ms, outcome, when),
		)
		self.connection.commit()

	def test_days_group_local_dates_and_sum_minutes(self):
		today = datetime.date(2026, 9, 19)
		self._tactic("2026-09-19 11:13:00", True, 480000)
		self._tactic("2026-09-19 11:20:00", False, 420000)
		self._endgame("2026-09-19 14:00:00", "kingFirst", True, 300000)
		self._tactic("2026-09-10 05:00:00", True, 60000)  # outside the 7-day window
		summaries = study_log.daily_summaries(self.connection, 7, today=today)
		self.assertEqual(len(summaries), 1)
		day = summaries[0]
		self.assertEqual(
			(day.tactics_attempts, day.tactics_solved, day.endgame_attempts, day.endgame_held),
			(2, 1, 1, 1),
		)
		self.assertEqual(day.total_minutes, 20)
		self.assertEqual(
			study_log.render_days(summaries),
			[
				"2026-09-19: tactics: 2 puzzles, 1 solved, 15 min; endgames: 1 positions, 1 held, 5 min. Total 20 min.",
			],
		)
		self.assertEqual(len(study_log.daily_summaries(self.connection, 30, today=today)), 2)

	def test_summary_comes_first_and_counts_stalemates(self):
		today = datetime.date(2026, 9, 19)
		self._tactic("2026-09-19 11:13:00", True, 480000)
		self._tactic("2026-09-18 11:20:00", False, 420000)
		self._endgame("2026-09-19 14:00:00", "mateQueen", True, 300000)
		self._endgame("2026-09-18 14:00:00", "mateQueen", False, 60000, outcome="stalemate")
		summaries = study_log.daily_summaries(self.connection, 7, today=today)
		self.assertEqual(
			study_log.render_summary(summaries, 7),
			[
				"2 days with study in the last 7, 21 min in all.",
				"Tactics: 2 puzzles, 1 solved.",
				"Endgames: 2 positions, 1 held, 1 stalemates.",
			],
		)

	def test_board_training_counts_in_the_day_and_in_the_period(self):
		self.connection.executescript(board_training_log.SCHEMA)
		self.connection.executemany(
			"INSERT INTO board_training_rounds (exercise_id, answered, correct, elapsed_ms, created_at)"
			" VALUES ('squareColor', ?, ?, ?, '2026-09-19 12:00:00')",
			[(20, 18, 60000), (10, 10, 60000)],
		)
		summaries = study_log.daily_summaries(self.connection, 7, today=datetime.date(2026, 9, 19))
		self.assertFalse(summaries[0].empty)
		self.assertEqual(
			study_log.render_summary(summaries, 7),
			["1 days with study in the last 7, 2 min in all.", "Board training: 30 questions, 28 right."],
		)
		self.assertEqual(
			study_log.render_days(summaries),
			["2026-09-19: board training: 30 questions, 28 right, 2 min. Total 2 min."],
		)

	def test_all_time_reaches_the_first_day(self):
		today = datetime.date(2026, 10, 24)
		self._tactic("2026-01-02 12:00:00", True, 60000)
		self._tactic("2026-10-24 12:00:00", True, 60000)
		summaries = study_log.daily_summaries(self.connection, None, today=today)
		self.assertEqual(len(summaries), 2)
		self.assertEqual(
			study_log.render_summary(summaries, None)[0],
			"2 days with study since 2026-01-02, 2 min in all.",
		)

	def test_empty_period(self):
		self.assertEqual(study_log.render_summary([], 1), ["Nothing recorded in the last 1 days."])
		self.assertEqual(study_log.render_summary([], None), ["Nothing recorded yet."])
		self.assertEqual(study_log.render_days([]), [])

	def test_lesson_progress_and_current_lesson(self):
		for _ in range(3):
			self._endgame("2026-09-19 10:00:00", "kingFirst", True)
		self._endgame("2026-09-19 10:30:00", "oppositionWhiteToMove", False)
		progress = study_log.lesson_progress(self.connection)
		by_id = {item.lesson.lesson_id: item for item in progress}
		opposition = by_id["kingAndOpposition"]
		self.assertEqual(opposition.firm, ("kingFirst",))
		self.assertEqual(len(opposition.pending), 5)
		self.assertEqual(opposition.attempted, 2)
		self.assertFalse(by_id["mateQueen"].complete)
		self.assertEqual(study_log.current_lesson(progress).lesson.lesson_id, "mateQueen")
		lines = study_log.render_progress(progress)
		self.assertIn("1a. Mate with queen and king: not started.", lines)
		self.assertTrue(
			any(line.startswith("2. The king and the opposition: 1 of 6 firm. Pending: ") for line in lines),
		)
		self.assertIn("You are at: 1a. Mate with queen and king.", lines)

	def test_a_drill_in_progress_names_the_drill_not_its_id(self):
		self._endgame("2026-09-19 10:00:00", "pawnVsKing", False)
		progress = study_log.lesson_progress(self.connection)
		drill = {item.lesson.lesson_id: item for item in progress}["kingAndPawnDrill"]
		self.assertEqual((drill.firm, drill.pending, drill.attempted), ((), ("pawnVsKing",), 1))
		self.assertIn(
			"3b. Promote and mate with king and pawn: 0 of 1 firm. Pending: King and pawn against king.",
			study_log.render_progress(progress),
		)
