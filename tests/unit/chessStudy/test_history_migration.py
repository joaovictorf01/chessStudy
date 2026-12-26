# This file is covered by the GNU General Public License.
# See the file COPYING.txt for more details.

"""The one-time move out of the old `tactic.db`, which held the puzzles and the history in a single file.

It rewrites the player's own data, so what is under test is that nothing of it
is lost: not in the usual case, not with a history older than some columns,
and not when a file is in use and the move has to be tried again.
"""

import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest import mock

from chessStudy.endgame import log as endgame_log
from chessStudy.tactic import store

OLD_PUZZLES = """
CREATE TABLE puzzles (id TEXT PRIMARY KEY, fen TEXT NOT NULL, moves TEXT NOT NULL, rating INTEGER);
INSERT INTO puzzles VALUES ('p1', '8/8/8/8/8/8/8/8 w - - 0 1', 'e2e4 e7e5', 1200);
"""
# `attempts` as it was before the rating existed.
OLD_ATTEMPTS = """
CREATE TABLE attempts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  puzzle_id TEXT NOT NULL,
  solved INTEGER NOT NULL,
  mistakes INTEGER NOT NULL,
  hints_used INTEGER NOT NULL,
  elapsed_ms INTEGER NOT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
INSERT INTO attempts VALUES (3, 'p1', 1, 0, 0, 900, '2026-04-18 10:00:00');
INSERT INTO attempts VALUES (7, 'p2', 0, 2, 1, 1500, '2026-04-19 11:00:00');
"""


def rows(path, sql):
	with closing(sqlite3.connect(path)) as connection:
		return connection.execute(sql).fetchall()


def tables(path):
	return {name for (name,) in rows(path, "SELECT name FROM sqlite_master WHERE type = 'table'")}


class MigrationTestCase(unittest.TestCase):
	def setUp(self):
		tmp = tempfile.TemporaryDirectory()
		self.addCleanup(tmp.cleanup)
		self.history = Path(tmp.name) / "tactic.db"
		self.puzzles = Path(tmp.name) / "puzzles.db"

	def make_old_file(self, *scripts):
		with closing(sqlite3.connect(self.history)) as connection:
			for script in (OLD_PUZZLES, *scripts):
				connection.executescript(script)

	def add_endgame_attempt(self):
		with closing(endgame_log.open_log(self.history)) as connection:
			endgame_log.record(
				connection,
				"kpk",
				"kpk-1",
				answer_correct=True,
				kept_result=True,
				moves=9,
				elapsed_ms=5000,
				outcome="won",
			)

	def split(self):
		return store.split_legacy_database(self.history, self.puzzles, self.history)

	def assert_history_kept(self, path):
		self.assertEqual(
			rows(
				path,
				"SELECT id, puzzle_id, solved, mistakes, hints_used, elapsed_ms, created_at FROM attempts",
			),
			[
				(3, "p1", 1, 0, 0, 900, "2026-04-18 10:00:00"),
				(7, "p2", 0, 2, 1, 1500, "2026-04-19 11:00:00"),
			],
		)


class SplitTests(MigrationTestCase):
	def test_puzzles_and_history_go_to_their_own_files(self):
		self.make_old_file(OLD_ATTEMPTS)
		backup = self.split()
		self.assertEqual(rows(self.puzzles, "SELECT id, rating FROM puzzles"), [("p1", 1200)])
		self.assertNotIn("attempts", tables(self.puzzles))
		self.assertNotIn("puzzles", tables(self.history))
		self.assert_history_kept(self.history)
		self.assert_history_kept(backup)

	def test_the_result_opens_and_keeps_counting(self):
		self.make_old_file(OLD_ATTEMPTS)
		self.split()
		with closing(store.connect(self.puzzles, self.history)) as connection:
			self.assertEqual(store.attempt_stats(connection).total, 2)
			connection.execute(
				"INSERT INTO attempts (puzzle_id, solved, mistakes, hints_used, elapsed_ms) VALUES ('p1', 1, 0, 0, 1)",
			)
			self.assertEqual(connection.execute("SELECT MAX(id) FROM attempts").fetchone()[0], 8)

	def test_rating_and_reviews_come_along(self):
		self.make_old_file(
			store.SCHEMA,
			"""
			INSERT INTO player_rating VALUES (1, 1432.5, 80.0, 0.06, '2026-09-08 09:00:00');
			INSERT INTO rating_history VALUES (4, 9, 1432.5, 80.0, 0.06, '2026-09-08 09:00:00');
			INSERT INTO review_attempts VALUES (2, 'p1', 1, 0, 0, 0, 700, '2026-09-09 09:00:00');
			""",
		)
		self.split()
		self.assertEqual(rows(self.history, "SELECT rating, deviation FROM player_rating"), [(1432.5, 80.0)])
		self.assertEqual(rows(self.history, "SELECT id, attempt_id FROM rating_history"), [(4, 9)])
		self.assertEqual(rows(self.history, "SELECT id, puzzle_id FROM review_attempts"), [(2, "p1")])

	def test_endgame_attempts_stay_with_the_history(self):
		self.make_old_file(OLD_ATTEMPTS)
		self.add_endgame_attempt()
		before = rows(self.history, "SELECT * FROM endgame_attempts")
		backup = self.split()
		self.assertEqual(rows(self.history, "SELECT * FROM endgame_attempts"), before)
		self.assertEqual(rows(backup, "SELECT * FROM endgame_attempts"), before)
		self.assertNotIn("endgame_attempts", tables(self.puzzles))

	def test_a_file_with_only_puzzles(self):
		self.make_old_file()
		self.split()
		self.assertEqual(rows(self.puzzles, "SELECT id FROM puzzles"), [("p1",)])
		self.assertEqual(rows(self.history, "SELECT COUNT(*) FROM attempts"), [(0,)])

	def test_never_overwrites_a_puzzle_database(self):
		self.make_old_file(OLD_ATTEMPTS)
		self.puzzles.write_bytes(b"theirs")
		with self.assertRaises(FileExistsError):
			self.split()
		self.assertEqual(self.puzzles.read_bytes(), b"theirs")
		self.assert_history_kept(self.history)

	def test_a_rename_that_fails_loses_nothing_on_the_next_try(self):
		# On Windows a rename fails while another program has the file open.
		for failing in (1, 2):
			with self.subTest(rename=failing):
				for path in self.history.parent.iterdir():
					path.unlink()
				self.make_old_file(OLD_ATTEMPTS)
				real, calls = Path.rename, []

				def rename(path, target):
					calls.append(path)
					if len(calls) == failing:
						raise PermissionError("in use")
					return real(path, target)

				with mock.patch.object(Path, "rename", rename), self.assertRaises(PermissionError):
					self.split()
				self.assertTrue(store.has_puzzles_table(self.history))
				self.assertFalse(self.puzzles.exists())
				backup = self.split()
				self.assert_history_kept(self.history)
				self.assert_history_kept(backup)


class SlimTests(MigrationTestCase):
	def test_only_the_puzzles_leave(self):
		self.make_old_file(OLD_ATTEMPTS)
		self.add_endgame_attempt()
		before = rows(self.history, "SELECT * FROM endgame_attempts")
		backup = store.slim_legacy_history(self.history)
		self.assertNotIn("puzzles", tables(self.history))
		for path in (self.history, backup):
			self.assert_history_kept(path)
			self.assertEqual(rows(path, "SELECT * FROM endgame_attempts"), before)
		self.assertEqual({path.name for path in self.history.parent.iterdir()}, {"tactic.db", backup.name})

	def test_a_replace_that_fails_leaves_the_history_in_place(self):
		self.make_old_file(OLD_ATTEMPTS)
		real, calls = Path.replace, []

		def replace(path, target):
			calls.append(path)
			if len(calls) == 2:
				raise PermissionError("in use")
			return real(path, target)

		with mock.patch.object(Path, "replace", replace), self.assertRaises(PermissionError):
			store.slim_legacy_history(self.history)
		self.assert_history_kept(self.history)
		store.slim_legacy_history(self.history)
		self.assert_history_kept(self.history)
