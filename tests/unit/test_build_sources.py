# This file is covered by the GNU General Public License.
# See the file COPYING.txt for more details.

"""The translation sources: the build and the translation tool see the same files, and every string carries a comment for translators.

`scons pot` (the CI's translation template) reads `buildVars.i18nSources`;
`tools/i18n.py` walks the package on its own. When a new folder was missing
from buildVars, the CI template silently lost every string in it.
"""

import glob
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
sys.path.insert(0, str(REPO))

import buildVars  # noqa: E402
import i18n  # noqa: E402


class TestBuildSources(unittest.TestCase):
	def test_build_vars_lists_every_translatable_source(self):
		listed = {
			(REPO / path).resolve()
			for pattern in buildVars.i18nSources
			for path in glob.glob(str(REPO / pattern))
		}
		walked = {path.resolve() for path in i18n.source_files()}
		self.assertEqual(sorted(map(str, walked - listed)), [], "files missing from buildVars.pythonSources")
		self.assertEqual(sorted(map(str, listed - walked)), [], "buildVars lists files the walker skips")

	def test_every_translatable_string_has_a_translators_comment(self):
		catalog: dict = {}
		for path in i18n.source_files():
			source = path.read_text(encoding="utf-8")
			i18n.Extractor(path, source.splitlines(), catalog).visit(i18n.ast.parse(source))
		missing = [
			f"{data['occurrences'][0][0]}:{data['occurrences'][0][1]} {msgid!r}"
			for (_context, msgid), data in catalog.items()
			if not data["comments"]
		]
		self.assertEqual(missing, [], "add a '# Translators:' comment right above each of these")
