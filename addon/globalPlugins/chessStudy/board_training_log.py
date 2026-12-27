# coding: utf-8
# pyright: basic

# This file is covered by the GNU General Public License.
# See the file COPYING.txt for more details.

"""Log of the board training rounds, in the same `tactic.db` as the rest of the player's history.

One row per round, finished or left halfway: which exercise, how many
questions were answered, how many right, and the time. My Study adds them up,
and the finished ones of the same length compete for the record.
"""

from pathlib import Path

from .board_training import RoundLength, Score, best_score
from .tactic.db import HISTORY_DB_PATH, load_store

SCHEMA = """
CREATE TABLE IF NOT EXISTS board_training_rounds (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  exercise_id TEXT NOT NULL,
  answered INTEGER NOT NULL,
  correct INTEGER NOT NULL,
  elapsed_ms INTEGER NOT NULL,
  length_id TEXT NOT NULL DEFAULT '',
  finished INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def _open(history_path: Path):
	store = load_store()
	import sqlite3  # NVDA's Python does not ship it: load_store makes it importable

	path = Path(history_path)
	path.parent.mkdir(parents=True, exist_ok=True)
	connection = sqlite3.connect(store.file_uri(path, "rwc"), uri=True)
	connection.executescript(SCHEMA)
	# The records came after the table; a round from before has no length and competes for none.
	existing = {row[1] for row in connection.execute("PRAGMA table_info(board_training_rounds)")}
	if "length_id" not in existing:
		connection.execute("ALTER TABLE board_training_rounds ADD COLUMN length_id TEXT NOT NULL DEFAULT ''")
	if "finished" not in existing:
		connection.execute("ALTER TABLE board_training_rounds ADD COLUMN finished INTEGER NOT NULL DEFAULT 0")
	return connection


def record(
	exercise_id: str,
	length: RoundLength,
	score: Score,
	*,
	finished: bool,
	history_path: Path = HISTORY_DB_PATH,
) -> None:
	connection = _open(history_path)
	try:
		connection.execute(
			"INSERT INTO board_training_rounds (exercise_id, answered, correct, elapsed_ms, length_id, finished)"
			" VALUES (?, ?, ?, ?, ?, ?)",
			(
				exercise_id,
				score.answered,
				score.correct,
				score.elapsed_ms,
				length.length_id,
				int(finished),
			),
		)
		connection.commit()
	finally:
		connection.close()


def best(exercise_id: str, length: RoundLength, *, history_path: Path = HISTORY_DB_PATH) -> Score | None:
	"""The record: the best finished round of this exercise and length, or None."""
	connection = _open(history_path)
	try:
		rows = connection.execute(
			"SELECT answered, correct, elapsed_ms FROM board_training_rounds"
			" WHERE exercise_id = ? AND length_id = ? AND finished = 1",
			(exercise_id, length.length_id),
		).fetchall()
	finally:
		connection.close()
	return best_score((Score(*row) for row in rows), length)
