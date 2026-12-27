# Manual checks in NVDA

What the unit tests cannot see. After a change, run the parts it touches, with the add-on linked into NVDA (see CONTRIBUTING.md) and plugins reloaded with NVDA+Control+F3.

## Any board

- Arrows move one square and stop at the edge with a sound; the square and piece are spoken.
- Enter on a piece, Enter on a destination: the move is spoken; a pawn to the last rank asks for the piece.
- A, M, F1, F3, F4 speak; Escape in the score sheet returns to the board.
- Escape on the board asks first when something would be lost, and closes the window.
- The board picture follows the focus after a fast run of arrows.
- Maximize with Windows+Up Arrow, and open and close the window menu with Alt+Space: the focus is back on the same square and the arrows work.
- On the analysis board, Alt+Left and Alt+Right move through the game and do not open the window menu.

## The Tab bar

- Game against the computer, two people and PGN replay: Tab opens "Game actions" on "Text mode, F5"; then position as text, save, offer a draw (not in a replay, nor after the end) and back to board. Past the last one, or Escape: back on the same square.
- Every board but the editor: Tab, Enter goes to the field "Move or command", without saying the square on the way.
- The computer checks while the bar is open: the focus goes to the king; Alt+Tab away and back returns to the square, not to the bar.
- Puzzle, endgame, analysis and editor boards: Tab and Shift+Tab open their own bars, as before.

## Text mode

- "Open the boards in text mode" checked in the settings: a game, a puzzle, a drill, a lesson, the analysis board and a PGN replay open with the focus in the field, said once; the editor opens on its squares. The first puzzle says "Loading training puzzle" and the filters after the field, and the next ones do not repeat the filters.
- The same, and F5 to the squares in a drill or a lesson: the next position opens on the squares too; a new game from the menu opens in the text mode.
- F5 on a square: the focus goes to the field "Move or command"; F5 there: back on the board, on the same square.
- e4 and Enter: the move is said once and the focus stays in the field; the computer's answer is said and the field keeps the focus.
- A check, by either side: one sound and the word "check" at the end of the move, nothing else.
- Checkmate: the move, "checkmate" and the winner, once each; a move typed afterwards says the game is over.
- h, l, c, p N, s e, b e4, a e4, m, d; closing the window of d gives the focus back to the field.
- Tab: field, history, pieces, Actions, field. Reading the history while the computer moves: the caret does not move.
- Pieces: the arrows read White's and then Black's, one type per line; after a move they are up to date, and nothing is said about it. Reading them while the computer moves: the caret stays on the same line.
- e7e8 typed with a pawn on the seventh: it asks for e7e8=Q, with no menu.
- Escape in the field asks in a dialog; No gives the focus back to the field.
- Alt+Tab away and back, and minimize and restore: the focus is where it was, also with a second board open.
- Puzzles: a right move says "Good move" and then the reply, without whose move it is; the last one goes straight to "Tactic solved". A wrong move is written in the history.
- Puzzles: hint, v, n, r typed in the field, and Control+H, N, R, Enter, F1, F2 there, do the same as on the board; Control+N and Control+Enter still ask for a second press, the typed commands do not.
- Puzzles: n during a review asks in a dialog; No gives the focus back to the field.
- Endgame drill: g, t, hint, n; the position n opens is also in the text mode.
- Endgame lesson: the question is answered with 1, 2 or 3, and a move typed before that repeats how to answer; F5 with the question open brings its menu on the board. u takes back, r restarts, and the next position is also in the text mode.
- Analysis: a move says its number only in the history; v lists the recorded moves with numbers and v 2 enters the second; "!?" alone marks the move; "c text" writes the comment; e, then e again while it thinks. Alt with the arrows, Control+E, Control+P and F7 work in the field; the comment and save dialogs give the focus back to it.
- Two people: draw, a move, draw by the other side ends the game; a move instead declines it.
- PGN replay: Enter alone plays the next move, prev takes it back, also from the last one.

## The position as text

- D on a game, a puzzle and the analysis board opens "Position" in browse mode; the arrows read it line by line; Copy copies it; Escape closes it and the focus is back on the board square.
- Control+C on any board says "FEN copied" and the clipboard has the FEN; in the Board Editor it still copies the editor's position.

## Game against the computer

- The engine answers; at the chosen strength it does not play instantly perfect moves.
- Control+S saves a PGN; Control+Shift+S saves a picture.
- Control+D before move 20: "The computer declines the draw." and its move follows. From move 20 in a level position, then a move: "The computer accepts the draw." and the game ends drawn. Control+D twice before moving: "Draw offer withdrawn", and the computer says nothing about a draw. Closing the window while it thinks: no error.

## Tactics

- The first move is played and spoken; the goal is said.
- A wrong move says so and settles the rating; the puzzle goes on.
- Control+H three times: themes, origin, destination.
- Control+N once mid-puzzle asks for a second press; twice skips.
- Control+R restarts, and the retry is not rated. Tab opens the actions bar; Escape returns.
- With a puzzle missed yesterday or before, Tactics opens with "Review 1 of N"; the title says "Review of tactic". A wrong move says it comes back tomorrow, with no rating sentence; a clean finish says when it comes back or that it is firm; Control+Shift+R shows the rating unchanged.
- Control+N during a review opens the skip question with No focused; Escape or No returns to the board and says so; Yes loads a new puzzle. After the last review the next puzzle says "Reviews done".
- My Study shows "Puzzles you missed" with the queue, and the day's reviews.
- Control+Shift+R on a square of the puzzle board speaks the tactics rating, during a puzzle and after it.

## Endgames

- The question (win, draw, loss) comes first; the answer is judged.
- A spoiled move is announced by the judge; Backspace takes back.
- Control+T and Control+Shift+T give hints; the end says hints count as practice.
- Control+N goes to the next position. Tab opens the actions bar.
- Lesson 3b comes after lesson 3 and offers "Book example" and "Random position" with the clock enabled; with the tablebases, Control+N puts the pawn on any file; promoting and mating says the moves with no target; My Study names the drill, not its id.

## Board training

- NVDA+Alt+X, Board Training: the exercise and the length are named; OK opens the window, which says the instruction, the record and "Press Enter to start" after the field; Enter brings the first question.
- Color of the square: l and d (c and e in Portuguese); the correction and the next question come in one message, not cut by the key. Enter alone repeats the question.
- Knight moves: a wrong answer says what is missing and what is extra.
- At the end: score, average, missed squares and the record (first, new or still the old one); reopening says the same record; Enter starts another round; Escape closes and the focus goes back. My Study counts the round, and one left halfway.

## Analysis board

- Moves for both sides; going back with Alt+Left and playing another move says "new variation".
- Alt+Up leaves the variation; Alt+Down lists the moves recorded.
- C writes a comment, Shift+C reads it; Control+1 to 6 mark, spoken in words.
- E speaks an evaluation; E twice thinks longer; Shift+E reviews the move; Control+E adds the engine line.
- A named opening is spoken; O repeats it; "out of theory" after the last book move.
- E with king and queen against king (tablebases installed) says "Tablebase: white wins..." and the best moves.
- X says the threat and its line; in check it says the threat is already on the board.
- Tab, "Play from here against the computer...": New Game opens with the FEN filled in and the side to move chosen; the game starts from that position.
- F7 reviews with spoken progress; F7 again stops; the summary lists the moments; Alt+Page Down / Up walk them, from the position before the move, the engine's move hidden by default.
- Control+S on a new game asks for the headers and says the file name; the file opens again with Analyse PGN File.
- Autosave: on an imported game, write a comment, close with Escape (no question), reopen from Analyse PGN File: the comment is there. Control+S says "Saved" without a dialog; Control+Alt+S opens the details. With the setting off, Escape asks again.

- My Games lists the saved games newest first with their notes; Enter opens one; a comment written there is in the list's count the next time. With an empty games folder it says where games go.

## Board editor

- Shift+K on e1 says "white king, e1"; k on e8 "black king, e8"; Delete empties; Enter says the square.
- Tab: switch whose move, a castling right (and "not possible" without king and rook), check the position, analyse.
- Control+C then Control+V round-trips the position; a non-FEN on the clipboard is refused.
- Escape with pieces on the board asks first.

## Lichess import

- Tools > Chess Study > Import Lichess Game: a link, a code, a username; the game opens and says its opening and clock on each move.
- T sums up both clocks. Importing the same game again says it opens your copy.
- A wrong code or no connection says why, in a message.

## Downloads

- With the network off, open the puzzle download: the status says it could not reach the server, and "Copy details" appears; pressing it says "Details copied" and the clipboard has the versions and the error.
- With the network off, start a tablebase download: the error message has "Copy details", which copies without closing the message; OK closes it.
- Progress is spoken every ten percent; Escape cancels; the next download resumes.
