# Unreleased

Versions follow the year, as NVDA's do: the first number is the year, the second the feature release within it, the third a release that only fixes. Up to 2.1.0 it was Semantic Versioning. The number is decided when the release is cut, from what this section holds.

# Chess Study 2026.1.0

## Improvements

- **Board Training**, new in the menu: questions about the empty board, answered by typing. **Color of the square** says "f5" and you type l or d, for light or dark; **Knight moves** says where the knight is and you type every square it can go to, and it tells which were missing. A round has 10, 20 or 40 questions, or 1, 3 or 5 minutes; at the end come the score, the average time and the squares you missed, and whether you beat your **record**, one for each exercise and length. It all goes into My Study.

- **Text mode (F5)**: a board played by typing, as in Lichess's blind mode, on every board but the editor. A field takes moves and commands (h lists them), the history keeps what was said, with each move on its own line and without the keys of the board, and the pieces of both sides are always written, one Tab after the history, with no window to open. F5 again goes back to the squares. **Open the boards in text mode**, in the settings, makes every board open like this; it is off by default.

- **"Type a move..." is gone from the board read with the arrows**: the text mode takes its place, as the first action of the Tab bar, so Tab, Enter still leads to a field that takes a move. In a game, Tab used to open that field; now it opens a bar of actions, which a PGN replay has too: text mode, position as text, save, offer a draw and back to the board.

- **A clearer board for whoever watches the screen.** The board opens in a normal window, sized to the screen, that can be moved, resized and maximized; it used to be a fixed square without a title bar, cut off on small screens. Beside the board are whose move it is, the moves, the last message spoken and the clocks. Each mark has its own symbol besides its color, and text and marks have the contrast WCAG asks for. The last-move arrow is thinner and passes under the pieces. "Visually highlight board interactions" now comes checked in New Game. The keys and the speech are the same.

- **Install from file...** in the puzzle database dialog: for a computer where NVDA can't reach the download server but a browser can. Download `puzzles-light.db.gz`, or all the parts of the complete one, from the puzzle database release, and choose them; the parts join in the right order whatever order they are picked in. The file is checked to be whole and a puzzle database before it replaces the installed one.

- **A new puzzle is one you have not tried before.** The draw used to avoid repeats only within a session, so a puzzle solved last week could come back as new. Now puzzles already attempted are left out while the plan and level still have untried ones; a missed one comes back through the review instead.

- **Redo missed puzzles** in the Tactics dialog: a session with every puzzle in the review queue, whatever its day, never rated, that ends when they run out. The button's name says how many there are and how many are due today.

- **A missed puzzle leaves the review after one clean review.** Missed one day, solved the next, done: it no longer comes back a second time three days later. The queue is worked out from your history, so puzzles that already have a clean review leave it as soon as this version opens.

- **The tactics rating notices a break.** Each day without a rated puzzle makes the rating a little less certain, as Glicko-2 intends: the number stays where it was, but after a long break the first puzzles move it more and the adaptive level draws from a wider range, until it finds your level again. After two or three months away the rating shows as provisional again. Training every day, almost nothing changes.

- **Puzzles no longer give the themes away.** The **Puzzle goal** action is gone from the Tab bar: it said the themes before you had looked at the position, which skips the hardest part, seeing that there is a tactic at all. A puzzle now opens with whose move it is, as in Lichess. The themes are said when the puzzle is solved, right after "Tactic solved"; while it is open, they are the first hint (Control+H), which counts as a miss and sends the puzzle to the review. Puzzle details (Control+F1) leave them out until the puzzle is solved.

- **My Study** opens with the whole period in a few lines: days with study and minutes, then puzzles and how many solved, reviews and how many clean, endgame positions, how many held and how many stalemates. The list by day comes after it. The period has a new choice, **All time**, besides today, 7 and 30 days.

## Fixes

- The picture of the board keeps the focused square marked after a move, and the last move highlighted after one is taken back.

- **A hint or Control+Enter no longer wins rating.** A rated puzzle solved after a hint, or finished with Control+Enter, counted as a win in the rating; only a wrong move counted as a failure. Now the first hint and Control+Enter settle the rating as a failure at that moment, as a wrong move does ("Counted as a failure"), and the puzzle goes on so you learn the solution.

- **Attacked by (A)** says the squares in your move notation style, as the piece list already did: with Anna, "knight at felix 3" instead of "f3"; with NATO, "foxtrot 3".

- **The material count (M)** names the colors on boards without a player: the analysis board, the editor, a PGN replay and a game between two people now say "rooks: White 2, Black 1" and "White is up 5". It used to count from White's side, or from the side at the bottom, and say "you", so studying a game from Black's side heard White's balance as yours. In a game against the computer, a puzzle or an endgame it still counts from your side.

- **The position as text (D)** now names the squares in your move notation style: with Anna, the pieces, the en passant square and the rank by rank lines say "eva 1" instead of "e1", as the last move already did; with NATO, "echo 1". The FEN stays as it is. A list with more than one piece uses the plural: "Pawns: a2, b2", not "Pawn".

# Chess Study 2.1.0

## Improvements

- **Score sheet (F4)** grouped as in Lichess's blind mode: one line per move number, White's and Black's moves together ("1. e4, e5"), in the order played; a game that starts with Black to move opens with "12... Nf6". It was one line per move, the latest first. It still opens on the latest move, now the last line: Up Arrow goes back through the game. On every board.

- **Reset tactics progress...** in the settings: starts the tactics over, erasing every puzzle attempt, the rating and the review queue, after a question whose default answer is No. Endgame progress and the settings stay, and a copy of the old history is saved first next to `tactic.db`. Deleting `tactic.db` by hand erases the endgame lessons too, since they live in the same file.

- **The position as text**: D on any board opens the whole position in a window read line by line (whose move, the last move, each side's pieces, castling, en passant, material, the board rank by rank and the FEN), with a Copy button. Control+C copies the FEN on every board, not only in the Board Editor. On the puzzle, endgame and analysis boards it is also in the Tab bar.

- **Copy details** when a download fails: the error message of the puzzle database and tablebase downloads, and the puzzle dialog when the list of databases cannot be fetched, have a button that copies what went wrong (the versions of Chess Study, NVDA and Windows, and every cause of the error, such as a certificate or a proxy), to paste in a report instead of copying it by ear. The NVDA log also keeps the full error now, and an unexpected error no longer leaves the dialog waiting forever.

- **Type a move**, as in Lichess's blind mode: in SAN (Nf3, exd5, O-O, e8=Q) or as its two squares (g1f3). Tab opens the field on a game board; on the puzzle, endgame and analysis boards it is the first action of the Tab bar ("Type a move..."). Case does not matter, 0-0 is castling, and a lowercase b is the b pawn when that move is legal. The arrows and Enter work as before. The manual's "Typing a move" has the details.

- Analysis board: the engine's answers (E, X, Shift+E and the F7 review) now also appear on the braille display, not only in speech, so the lines can be read at your own pace. NVDA's braille setting "Show messages" decides how long they stay.

- **NVDA+Alt+X now shows the Chess Study menu** from anywhere, instead of opening Tactics: every part of the add-on is one key away. Tactics keeps its own shortcut, with no key by default; assign NVDA+Alt+X or another key to it in Input Gestures, Chess Study category, to have the old behaviour back.

- Game review (F7): after the accuracy, says how many of your moves were the engine's own choice ("The engine's move in 12 of your 30 moves."), so the review tells what went right as well as the critical moments.

- Game review (F7): finds your only moves, where the engine's move was the one that held and every other gave away a lot (taking back a piece and forced moves do not count). The summary names them after the critical moments ("2 only moves: move 18, move 27."), Alt+Page Down visits them, and they get the "!" mark when the move has no mark of yours. The engine now looks at its two best moves in each position; in the same time, that costs almost nothing in depth.

- Add-on Store: a shorter description that says what each part is for, in English, Portuguese and Spanish.

- Manual: Getting started says to install from the Add-on Store and opens the menu with NVDA+Alt+X, and the note for Chessmart users moved to the end.

## Fixes

- Tactics, Select Themes: NVDA now says whether each theme is checked or not checked. The list drew its checkboxes itself and never reported their state, so it was impossible to know by ear what was selected. With one theme, the Themes field now says "1 selected" in the singular in Portuguese and Spanish.

- My Games: a game where your Lichess user played Black now opens from Black, as it does when imported; it always opened from White.

# Chess Study 2.0.0

## Added

- Spanish: the whole interface is translated (it fell back to English for everything added since 1.0.0), and the manual has a Spanish version.

## Changed

- **Chessmart is now Chess Study**, with a new add-on ID (`chessStudy`), at the request of Musharraf Omer, the original Chessmart's author. NVDA treats it as a new add-on: remove Chessmart and install Chess Study. On its first start it takes over Chessmart's data folder (rating, history, review queue, puzzle database, tablebases) by renaming it, copies Chessmart's settings, and keeps `Documents\Chessmart` as the games folder while it exists. The repository is now joaovictorf01/chessStudy.

# Chessmart 1.2.0

## Added

- **Lesson 3b, Promote and mate with king and pawn**, in Endgames: lesson 3 played to the end. The drill had been in the add-on since 1.1.0, random positions with a pawn on any file included, but no lesson opened it. The first position of every drill is now called "Book example" (it said "Capablanca's example", which only lessons 1a and 1b are). My Study names a drill lesson in progress by its name, not by an internal id.
- The computer answers a draw offer. Control+D against the computer used to say "Draw offered." and nothing happened; now the computer answers on its turn: "The computer accepts the draw." when it judges the position level or worse for itself, "The computer declines the draw." otherwise, and always before move 20.
- The game review follows NVDA's "Progress bar output" setting: with beeps (NVDA's default), a short beep for every position reviewed, rising like NVDA's progress bars; with speech, the quarters as before; both, or nothing. The start says the time the way a person does: "about 1 minute and 30 seconds", not "about 86 seconds".
- **My Games...** in the menu: the games in the games folder, the most recently changed first, each with its date, players, result and how much it is annotated (comments, marks, variations). Enter opens it on the analysis board. A shortcut is in Input Gestures, with no key by default.
- The analysis board saves by itself: once a game has a file (saved once, opened from a single-game PGN, or imported from Lichess), every move, comment, mark and engine line is written to it as it happens. A setting, "Save analysed games automatically", turns it off. Control+S now saves quietly to the game's file; Control+Alt+S opens the players, event, date and result, which Control+S used to open every time.
- **Review of the puzzles you missed.** A puzzle you missed (a wrong move, a hint, or the solution played with Control+Enter) comes back the next day, before any new puzzle: up to 3 open each tactics session, oldest first, whatever the plan and level. A clean review (no wrong move, no hint) brings it back once more three days later; the second clean review in a row makes it firm and it leaves the queue; a slip starts it over. Reviews are never rated -- the solution was already seen -- but they count: the session status says how many were clean, and My Study shows the queue (due today, waiting, firm) and the reviews of each day. Skipping a review with Control+N or Next puzzle asks first, with No as the default. Puzzles missed before this version enter the queue too.
- "Play from here against the computer..." in the analysis board's Tab bar opens New Game with the position filled in and its side to move as the player's, so the engine strength and clock are still chosen there.
- E on the analysis board answers from the Syzygy tablebases, when installed and with five pieces or fewer: the exact result ("white wins: 12 moves to the next pawn move, capture or mate") and the moves that keep it, through the endgame judge already used by the drills.
- X on the analysis board, as on Lichess: the threat, the move the other side would play if it were its turn, with its evaluation and line; worked out by handing the move over (engine_eval.threat_position), refused in check.
- The game review says each player's accuracy, with Lichess's formula (AccuracyPercent.scala). Checked against a real Lichess game: the same accuracy (87 and 96) and the same eleven move judgments from the same evaluations.
- **Game review** (F7 on the analysis board): the engine evaluates every main-line position once, judges each move with Lichess's rules and says the critical moments; Alt+Page Down / Up walk them, each on the position before the move. Settings choose whose moves, from which verdict, how many at most, what the engine reveals (by default only where the move went wrong), the time per position and whether theory is skipped. Suggested marks go only on moves left unmarked.
- **Board Editor**: set up a position with the piece letters (Shift for White), Delete to empty a square, Control+C and Control+V for FEN; Tab switches whose move and each castling right (which follow the kings and rooks), checks the position and says what is wrong in words, and opens it on the analysis board. Import Lichess Game offers a Lichess link found on the clipboard.
- **Import Lichess Game...**: a game link, code or username (last game) downloads the game with the clock of every move into the games folder and opens it on the analysis board. Moving through the game says the clock and the time each move took; T sums up time trouble, the lowest clock and the longest think for both sides. Lichess's evaluations are not imported. A second import of the same game opens the saved copy with its notes. Comments are read and edited without the `[%clk]` and `[%eval]` annotations, which are kept in the file.
- The engine line added with Control+E also carries the evaluation as `[%eval ...]`, the annotation Lichess and ChessBase read and draw in their evaluation chart.
- The picture of the board, for whoever watches the screen, uses Lichess's brown board: cream and brown squares (the old pink and red made the white pieces hard to see), file letters and rank numbers on the margin, the last move in yellow-green, and the king in check glowing red. The focus ring colours are distinct again: blue for the focused square, green for a legal destination, red for a square the piece cannot go to (it was green too), purple for the piece picked up.
- Engine analysis on the analysis board. E evaluates the position, a sentence each, in the order that matters: who is better, the best move, a three-move line, two other candidates (twice for a longer think); Shift+E reviews the move that led to the position against the engine's best, with Lichess's thresholds (inaccuracy, mistake, blunder) and the mark they suggest; Control+E adds the engine's line as a variation. Tab opens every analysis action as a bar, with its key, including flipping the board.
- Opening names on the analysis board, from the Lichess opening table (lichess-org/chess-openings, CC0), looked up by position: a move that reaches a named opening says it, the first move out of the table says "out of theory", O says the opening at any point, Shift+E calls a theory move theory, and saving writes the ECO and Opening tags. `tools/build_openings.py` rebuilds the table.
- Stockfish 16, the official 64-bit build, replaces the unofficial 32-bit Stockfish 14 build for games against the computer, endgame drills and analysis. Stronger and official. The executable is smaller (41 MB against 49 MB), but its neural network does not compress, so the package grows by about 6 MB (from 35 to 41 MB).
- **Record and Analyse Game** and **Analyse PGN File...**: a board where both sides are entered from the keyboard and nothing ends the session. A different move where the line already continues starts a variation; Alt+Left/Right walk the line, Alt+Up leaves the variation, Alt+Down lists the moves recorded from the position, Backspace takes back the last move of a line. Each move takes a comment (C writes, Shift+C reads) and a mark (Control+1 to 6: ! ? !! ?? !? ?!, spoken in words). Control+S asks for players, event, date and result and saves to the games folder, a new setting (default `Documents\Chessmart`), as `year-month-day_White-vs-Black.pgn`.
- **NVDA+Alt+X** opens Tactics from anywhere. Scripts for a random puzzle, Endgames, My Study and New Game are in the Input Gestures dialog, under Chessmart, with no default key.

## Changed

- The submenu under NVDA's Tools menu and the settings dialog are called Chessmart in English too; they were still "Chessboard", the name they had in the original add-on.
- The manual is up to date with every feature: every menu item, the dialogs, every Tab bar, and which board commands do not apply on the training and analysis boards. It now has a Brazilian Portuguese version, which NVDA's Help button opens when NVDA is in Portuguese.
- The description in the Add-on Store lists what the add-on does now: tactics with reviews of missed puzzles, endgames judged by the tablebases, game recording and analysis with Stockfish 16, game review and Lichess import, and play against the engine or a friend.

## Removed

- The Python 3.7 copies of the `http`, `xml`, `concurrent` and `asyncio` standard-library packages, three `.pyd` extension modules of the same vintage and a `cached_property` backport, bundled since 2021 for the online-play client. The add-on used to swap NVDA's own `http` and `xml` packages for these process-wide at load time, so every add-on and NVDA component that imported them afterwards got 2018-era code, and the puzzle and tablebase downloads ran on that HTTP client. NVDA 2026 ships Python 3.13 with a complete standard library; the add-on now uses it and nothing else in NVDA is touched. The package shrinks by about 1.3 MB.
- Leftovers of the online-play removal and other code nothing used: an unused dialog base and the third-party `sized_controls` module bundled for it, the Lichess-style `;` time-control parser, an unused signal, an unused sound, and a few methods and flags no code read. No behaviour changes.
- Online play on lichess.org. It had been "coming soon" since 2022: a half-built client, a disabled menu entry and 6 MB of bundled networking libraries. Playing online with a screen reader is what lichess.org itself does well; this add-on is the local side — play the engine, tactics, endgames, PGN. The package shrinks accordingly.

## Fixed

- Control+Shift+R on the puzzle board, the tactics rating, did nothing: the key was on the board, and NVDA only hears keys on the focused square.
- In Portuguese, the tablebase verdict and the engine evaluation now agree with the side: "brancas ganham", "pretas claramente melhores" (they said "brancas ganha", "pretas claramente melhor"). The help text of Replay PGN File no longer says "Load an replay".
- Found by an independent review of the new code, before any release: editing the main line while F7 ran broke the review (or, after promoting a variation of the same length, matched evaluations to the wrong moves); it now says the game changed and asks for F7 again, and a critical moment whose move was taken back is no longer offered. Control+E on a position where the engine agrees with the move played replaced that move's comment and clock; recorded moves are now never touched, and the engine's comment goes on the first move its line adds. Closing the board during Shift+E could leave a Stockfish process running; closing during F7 or quitting NVDA waited for the whole review; answers from the engine could be spoken after the window closed; E pressed twice while X or F7 ran left a long think pending; a new comment did not reach the score sheet; M on the analysis board counted from the side to move, now from the side at the bottom; a Lichess download cut short, or a failed save of a game or picture, raised into NVDA instead of being said.
- python-chess, the chess library inside the add-on, goes from 1.7.0 (2021) to 1.11.2 (2025): among the fixes, a SAN such as "d5" no longer matches the capture "cxd5" when a PGN is read, engine communication handles unusual option names and whitespace, and the tablebase checks that the board matches its variant. The bundled 1.7.0 had been reformatted but not changed; 1.11.2 goes in untouched. The Crazyhouse pocket (F6, dropping pieces) now reads the library's public API, which 1.11 requires.
- An en passant capture by Black was announced as a plain move, with the plain-move sound: the captured pawn was looked for one rank below the destination, which is right for White only.
- Shift+E on the analysis board judges moves into or out of a forced mate as Lichess does (lila, Advice.scala): walking into mate is a blunder, a mistake when already more than 7 pawns down, an inaccuracy past 10; letting a forced mate go, the same the other way; a slower mate is not marked. A mate used to count as a huge centipawn value, which called some lost-anyway moves blunders.
- Internal: one verification command, `tools/check.py`, run by CI too; `AGENTS.md`, `docs/ARCHITECTURE.md` and `docs/MANUAL_CHECKS.md`; a test that fails if a module meant to run without NVDA imports it; the database test no longer skips itself on a machine with a puzzle database installed; HTTP errors during downloads close their connection. The unused `wx_svg` library (a Python 3.7, 32-bit build NVDA could not load) is removed.
- Translations: every string now carries a comment for translators (133 had none, most of them in the tactics board), and the provisional rating is said in whole sentences ("Provisional rating 1450, up 40.") instead of a prefix glued to another sentence, which no language but English could translate well.
- Internal (architecture review, finding 11): the Tab bar of the puzzle, endgame and analysis boards is one piece of code (`actions_bar.py`) instead of three copies; the two endgame boards record attempts and say the tablebase-hints sentence through one helper each; the puzzle and tablebase download dialogs share their progress, speech and cancel code (`download_base.py`); Tactics and Random Puzzle open a session through one function. No behaviour changes.
- The picture of the board (for whoever watches the screen) no longer starts a conversion process for every arrow key: at most one runs at a time, a burst of keys collapses into the latest position, and a late picture can no longer cover a newer one with the highlight of a square already left. The picture itself is unchanged; the analysis board also draws the last move as an arrow, as the PGN replay does.
- The sizes of the puzzle databases were out of date wherever they were written down: the README and the question that opens Tactics said 76 MB and 745,000 puzzles for the light one and 591 MB for the complete one, against 90 MB / 879,000 and 618 MB / 6.1 million today. The question no longer carries a number -- the download dialog already lists the exact size and count of each, read from the manifest -- and the README rounds and says they grow every month.
- The light puzzle database could not be downloaded at all: the published `puzzles-light.db.gz` came from one run of the build tool and the manifest that signs it from a later one, so the file was the right size to the byte and had a different SHA-256. The add-on did what it should -- refuse it and fetch it again -- but it did that silently, three times, which looked like the download restarting by itself. The published manifest now describes the file that is actually there (the database itself was sound: 879,121 puzzles, same Lichess base). A retry now says which file failed, why, and which attempt this is, and writes the same to the NVDA log. `tools/verify_puzzles.py` checks a manifest against its files, locally before publishing and against the release afterwards, and the monthly Action runs it at both points; the Action also takes the list of files to upload from the manifest, instead of a glob that also picked up the 618 MB archive GitHub refuses and left the release half published.
- Closing a board now releases it: every board (game, puzzle, endgame position, PGN replay) connected callbacks to the add-on's signals and nothing ever removed them, so each board played since NVDA started stayed in memory with its 64 squares, its score sheet and its closed engine wrapper. The dialog now drops the board's receivers when it closes.
- Internal: message boxes and the dialogs opened from the menu use NVDA's `MessageDialog` and `displayDialogAsModal` instead of `gui.messageBox` and `gui.runScriptModalDialog`, which NVDA 2025.1 deprecated (each call was logging a deprecation warning). Error messages keep the error icon and sound, warnings the alert sound. The clock warnings (time passing, time critical) are played through NVDA's own audio output like every other sound of the add-on, instead of through wx, so they follow NVDA's output device and audio ducking.
- Internal: a failed board-image conversion is logged as an error instead of a bogus exception ("NoneType: None") in the NVDA log; log calls use lazy formatting; the plugin's `terminate` calls NVDA's; the last three Portuguese code comments are in English.
- Puzzle download: a manifest that carries no SHA-256 for the file or for one of its parts is refused before anything is downloaded ("manifest has no checksum for ..."); the check used to be skipped silently when the hash was missing.
- Endgames: Control+N in a drill opened the Syzygy tablebase again for every candidate position it tried (up to 2000 times), a visible pause with the 5-piece set installed; it is now opened once per draw.
- IBCA notation (F3) said "schwarts" (black) for white; white is now "weiss" and black "schwarz". At game over the reason is spoken in your language ("stalemate", "threefold repetition", "insufficient material"...) instead of the English internal name. Crazyhouse pocket counts and the "X versus Y" line of the PGN game list are translatable too.
- New Game: an invalid time control or starting FEN no longer closes the dialog with an internal error after the message; the dialog stays open so the value can be corrected.
- Replay PGN File: the game list showed the date where the event and the site should be; a file without a `Result` tag, with an unusual result, or saved in Latin-1 no longer produces an error tone but lists as "Unknown result" (or with a replaced character in a name); a file that cannot be read is announced ("Could not read the PGN file. Details: ..."). Backspace now really takes the last replayed move back, as the README always said, and moves the focus to the square the piece came from.
- Game against the engine: when the engine resigns, the board now ends the game and says which side resigned; it used to fail silently (an internal error in the NVDA log) and the game never ended.
- Control+S and Control+Shift+S (save the game as PGN, save the board as an image): the save dialog is now opened on NVDA's main thread, as wx requires; opening it from a worker thread could freeze or crash NVDA.
- Puzzle download dialog: when the list cannot be fetched, the message now carries the exact error ("Details: ..."), so a report of "could not reach the download server" already says whether it was the network, a proxy or a certificate. The first status says to wait for the list; if the list cannot be fetched, the button becomes **Try again** instead of leaving everything disabled.
- README: the submenu is under NVDA menu > Tools.

# Chessmart 1.1.0

- **Endgames...** in the menu. Five mate drills against the engine at full strength: queen, rook, two rooks (the ladder), two bishops, and bishop and knight against a bare king. The book position opens each drill; Control+N draws a random one (two bishops always on opposite colours). Optional clock; at the end the board counts the moves against the target (under 10, 20 or 35) and names a stalemate for what it is.
- King and pawn against king as a drill too: with the tablebases installed, Control+N draws a pawn of any file, rook pawns included, and only positions the tablebase calls won. Without them, the four checked examples.
- Nine endgame lessons that follow the order of the endgame courses (Silman's *Complete Endgame Course*; De la Villa's *100 Endgames You Must Know*): the king and the opposition; king and pawn against king (rule of the square, king in front, pawn on the sixth); a piece against a pawn; pawns on both sides; rook and pawn against rook (Philidor, the passive rook, Lucena); queen against a pawn on the seventh; bishop and rook pawn; and the rook endings that decide games (the short side, Vancura, the back-rank defence, the rule of five, the rook behind the passed pawn), each with its right and wrong version. Forty positions, every one checked against the Syzygy tablebase before it went in. Each position asks win, draw or loss for your side, tells the rule, and is then played out against the engine; Backspace takes a move back, Control+N goes to the next position.
- Syzygy tablebases (3 to 5 pieces, WDL and DTZ) downloaded file by file from the Lichess mirror, checked by SHA-256, resumable. With them installed the board judges every move of the player in a drill or lesson ("that move let the win slip"), Control+T says the theoretical result and how many moves to the next irreversible move, Control+Shift+T the moves that keep the result. Help from the tablebase counts as practice, not as a held result.
- Every drill and lesson attempt is recorded in the player's history (`tactic.db`): answer, whether the result was held, moves, time, and the starting position. The Endgames dialog shows how many times in a row each position was held; three in a row without help makes it firm.
- **My Study...** in the menu: how much and how you studied, by day (tactics: puzzles, solved, minutes; endgames: positions, held, minutes; totals for today, 7 or 30 days), and how far the endgame lessons go: which positions are firm, which are pending, and where you are. One text, copyable to the clipboard.
- Tactics: Control+N in the middle of a puzzle now asks for a second press and names the puzzle ("Press Control+N twice to skip tactic X"); the skipped id is also written to the NVDA log. A finished puzzle still moves on with one press.
- Spanish translation (first pass, theme names from the official Lichess translation; native review welcome). The changelog in the add-on store is now translated too.

# Chessmart 1.0.2

- Escape asks before leaving a game in progress: "No, keep playing" or "Yes, leave". It used to close the board at once, and the closed board kept the engine running, the clock ticking and an online game open on Lichess. Leaving now shuts the engine down, resigns (or aborts, in the first two moves) the online game and frees the window.
- A puzzle you have not touched (no move, no mistake, no hint) is no longer counted as a failure when you move on or leave.
- Online games: the board no longer raises an error when the game starts (it called a method the window never had); the clock shown is the server's. A draw offer from the opponent now opens the accept/decline menu and the answer reaches the server; a resignation names the right side; a move the server refuses is announced instead of crashing; the game stream reconnects after an error, as it was meant to.
- Challenge levels renamed so the list says what they are: beginner, intermediate, advanced, hard and adaptive, each spoken with its rating range. Saved settings with the old names keep working.
- Puzzle themes have real names and descriptions ("Mate in one", "Attack on f2 or f7", "Smothered mate") instead of the raw Lichess tags split on capitals ("Mate In1", "Attacking F2 F7", "Super G M"); the theme picker reads the description with each theme.
- Training plans name the motifs they cover.
- Internal: typed database layer, single source of truth for the training setup, unit tests for the database access, the rating and the trainer rules.

# Chessmart 1.0.1

- The complete puzzle database (about 620 MB) is now published and downloaded in parts of 300 MB: GitHub refuses to store a single asset that large. Each part is verified as it arrives, a part that fails is retried on its own, and the whole file is verified at the end. Older manifests without parts keep working.
- Unit tests for the download and the move notation now run in CI.

# Chessmart 1.0.0

First public release of the tactics trainer built on Musharraf Omer's Chessmart.

- Lichess puzzle database downloaded on demand from the add-on (light, 76 MB, or complete, 591 MB), regenerated every month from the Lichess open database and offered as an update, never installed automatically.
- Player history (attempts, Glicko-2 rating, evolution) kept in its own file, untouched by database updates.
- Adaptive challenge level that follows your tactics rating; training plans by theme; puzzle by id.
- Next puzzle drawn in the background and theme catalog built in the background: the screen reader never waits.
- Move notation configurable in the settings: descriptive, SAN, UCI, literate, NATO and anna (the names blind players use at the board).
- Runs on NVDA 2026.1 and later (64-bit Python 3.13) without any Python installed on the machine.
- Brazilian Portuguese translation.
