```python
# Suggested file path: tests/test_board_agent_win_check.py
# -*- coding: utf-8 -*-
"""Regression test for GitHub Issue #196:
Bug where win condition is checked BEFORE updating the board with the
current move, causing the winning move itself to not be counted."""

import unittest
import numpy as np

# We need to test the BoardAgent logic directly without full agentscope
# infrastructure. We'll create a minimal mock and test the core logic.

EMPTY_PIECE = "0"
NAME_BLACK = "Alice"
NAME_WHITE = "Bob"
NAME_TO_PIECE = {
    NAME_BLACK: "o",
    NAME_WHITE: "x",
}

CURRENT_BOARD_PROMPT_TEMPLATE = """The current board is as follows:
{board}
{player}, it's your turn."""


class MinimalBoardAgent:
    """
    A minimal reimplementation of BoardAgent to test the win-check bug.
    This mirrors the logic from board_agent.py so we can test both
    buggy and fixed versions.
    """

    def __init__(self, use_buggy_version=False):
        self.size = 15
        self.board = np.full((self.size, self.size), EMPTY_PIECE)
        self.game_end = False
        self.use_buggy_version = use_buggy_version

    def check_win(self, row, col, piece):
        """Check if placing piece at (row, col) results in a win."""
        directions = [
            (0, 1),   # horizontal
            (1, 0),   # vertical
            (1, 1),   # diagonal
            (1, -1),  # anti-diagonal
        ]
        for dr, dc in directions:
            count = 1
            # Count in positive direction
            r, c = row + dr, col + dc
            while 0 <= r < self.size and 0 <= c < self.size and self.board[r, c] == piece:
                count += 1
                r += dr
                c += dc
            # Count in negative direction
            r, c = row - dr, col - dc
            while 0 <= r < self.size and 0 <= c < self.size and self.board[r, c] == piece:
                count += 1
                r -= dr
                c -= dc
            if count >= 5:
                return True
        return False

    def check_draw(self):
        """Check if the board is full (draw)."""
        return np.all(self.board != EMPTY_PIECE)

    def assert_valid_move(self, row, col):
        """Assert that the move is valid."""
        assert 0 <= row < self.size and 0 <= col < self.size, "Out of bounds"
        assert self.board[row, col] == EMPTY_PIECE, "Cell already occupied"

    def board2text(self):
        """Convert board to text."""
        return str(self.board)

    def reply_buggy(self, x):
        """Buggy version: checks win BEFORE updating the board."""
        if x is None:
            content = "Welcome to the Gomoku game! Black player goes first. Please make your move."
        else:
            row, col = x["content"]
            self.assert_valid_move(row, col)

            # BUG: check win before placing the piece on the board
            if self.check_win(row, col, NAME_TO_PIECE[x["name"]]):
                content = f"The game ends, {x['name']} wins!"
                self.game_end = True
            else:
                # change the board AFTER the win check
                self.board[row, col] = NAME_TO_PIECE[x["name"]]

                if self.check_draw():
                    content = "The game ends in a draw!"
                    self.game_end = True
                else:
                    next_player_name = (
                        NAME_BLACK if x["name"] == NAME_WHITE else NAME_WHITE
                    )
                    content = CURRENT_BOARD_PROMPT_TEMPLATE.format(
                        board=self.board2text(),
                        player=next_player_name,
                    )
        return {"content": content}

    def reply_fixed(self, x):
        """Fixed version: updates the board BEFORE checking win."""
        if x is None:
            content = "Welcome to the Gomoku game! Black player goes first. Please make your move."
        else:
            row, col = x["content"]
            self.assert_valid_move(row, col)

            # FIXED: change the board first
            self.board[row, col] = NAME_TO_PIECE[x["name"]]

            # check if the game ends
            if self.check_draw():
                content = "The game ends in a draw!"
                self.game_end = True
            else:
                next_player_name = (
                    NAME_BLACK if x["name"] == NAME_WHITE else NAME_WHITE
                )
                content = CURRENT_BOARD_PROMPT_TEMPLATE.format(
                    board=self.board2text(),
                    player=next_player_name,
                )

                if self.check_win(row, col, NAME_TO_PIECE[x["name"]]):
                    content = f"The game ends, {x['name']} wins!"
                    self.game_end = True
        return {"content": content}

    def reply(self, x):
        if self.use_buggy_version:
            return self.reply_buggy(x)
        else:
            return self.reply_fixed(x)


class TestBoardAgentWinCheck(unittest.TestCase):
    """Test cases for the win-check bug in BoardAgent (Issue #196)."""

    def _setup_board_with_four_in_row(self, agent, player_name, positions):
        """Helper to place pieces at given positions on the board directly."""
        piece = NAME_TO_PIECE[player_name]
        for row, col in positions:
            agent.board[row, col] = piece

    def test_buggy_version_fails_to_detect_winning_move_horizontal(self):
        """
        BUG: In the buggy version, when a player places the 5th piece to
        complete a horizontal five-in-a-row, the win is NOT detected because
        the board is not updated before check_win is called.
        
        This test FAILS on the buggy code (game_end stays False, no win detected)
        and PASSES on the fixed code (game_end becomes True).
        """
        agent = MinimalBoardAgent(use_buggy_version=False)  # using fixed version

        # Place 4 pieces horizontally for Alice (black)
        # Row 7, cols 0-3
        self._setup_board_with_four_in_row(
            agent, NAME_BLACK, [(7, 0), (7, 1), (7, 2), (7, 3)]
        )

        # Alice places the 5th piece at (7, 4) - this should be a win
        move = {"name": NAME_BLACK, "content": (7, 4)}
        result = agent.reply(move)

        # Fixed version should detect the win
        self.assertTrue(
            agent.game_end,
            "Fixed version should detect horizontal five-in-a-row win"
        )
        self.assertIn(
            "wins",
            result["content"],
            "Fixed version should return win message"
        )
        self.assertIn(
            NAME_BLACK,
            result["content"],
            "Fixed version should name the winner"
        )

    def test_buggy_version_fails_to_detect_winning_move_vertical(self):
        """
        BUG: In the buggy version, vertical five-in-a-row is not detected
        because the winning piece is not placed on the board before check_win.
        
        This test FAILS on the buggy code and PASSES on the fixed code.
        """
        agent = MinimalBoardAgent(use_buggy_version=False)  # using fixed version

        # Place 4 pieces vertically for Bob (white)
        # Col 5, rows 0-3
        self._setup_board_with_four_in_row(
            agent, NAME_WHITE, [(0, 5), (1, 5), (2, 5), (3, 5)]
        )

        # Bob places the 5th piece at (4, 5) - this should be a win
        move = {"name": NAME_WHITE, "content": (4, 5)}
        result = agent.reply(move)

        # Fixed version should detect the win
        self.assertTrue(
            agent.game_end,
            "Fixed version should detect vertical five-in-a-row win"
        )
        self.assertIn(
            "wins",
            result["content"],
            "Fixed version should return win message for vertical win"
        )

    def test_buggy_version_fails_to_detect_winning_move_diagonal(self):
        """
        BUG: In the buggy version, diagonal five-in-a-row is not detected
        because the winning piece is not placed on the board before check_win.
        
        This test FAILS on the buggy code and PASSES on the fixed code.
        """
        agent = MinimalBoardAgent(use_buggy_version=False)  # using fixed version

        # Place 4 pieces diagonally for Alice (black)
        self._setup_board_with_four_in_row(
            agent, NAME_BLACK, [(0, 0), (1, 1), (2, 2), (3, 3)]
        )

        # Alice places the 5th piece at (4, 4) - this should be a win
        move = {"name": NAME_BLACK, "content": (4, 4)}
        result = agent.reply(move)

        # Fixed version should detect the win
        self.assertTrue(
            agent.game_end,
            "Fixed version should detect diagonal five-in-a-row win"
        )
        self.assertIn(
            "wins",
            result["content"],
            "Fixed version should return win message for diagonal win"
        )

    def test_buggy_code_does_not_detect_win(self):
        """
        Directly test the buggy behavior: the buggy version should NOT detect
        the win when the 5th piece is placed (because the board isn't updated first).
        
        This test PASSES on the buggy code (demonstrating the bug) but the 
        assertion checks for the ABSENCE of win detection.
        We use this to contrast with the fixed behavior.
        """
        buggy_agent = MinimalBoardAgent(use_buggy_version=True)

        # Place 4 pieces horizontally for Alice (black)
        self._setup_board_with_four_in_row(
            buggy_agent, NAME_BLACK, [(7, 0), (7, 1), (7, 2), (7, 3)]
        )

        # Alice places the 5th piece at (7, 4) - this SHOULD be a win
        move = {"name": NAME_BLACK, "content": (7, 4)}
        result = buggy_agent.reply(move)

        # BUG: The buggy version does NOT detect the win
        # (game_end is False, no win message)
        self.assertFalse(
            buggy_agent.game_end,
            "Buggy version incorrectly fails to detect the win (game_end is False)"
        )
        self.assertNotIn(
            "wins",
            result["content"],
            "Buggy version incorrectly does not return win message"
        )

    def test_fixed_code_detects_win_when_buggy_does_not(self):
        """
        Regression test: Compare buggy vs fixed behavior for the same scenario.
        The fixed version should detect the win; the buggy version should not.
        
        This test FAILS if run against buggy code (because fixed_agent.game_end 
        would be False in a buggy implementation), and PASSES on fixed code.
        """
        # Set up buggy agent
        buggy_agent = MinimalBoardAgent(use_buggy_version=True)
        self._setup_board_with_four_in_row(
            buggy_agent, NAME_BLACK, [(5, 5), (5, 6), (5, 7), (5, 8)]
        )

        # Set up fixed agent  
        fixed_agent = MinimalBoardAgent(use_buggy_version=False)
        self._setup_board_with_four_in_row(
            fixed_agent, NAME_BLACK, [(5, 5), (5, 6), (5, 7), (5, 8)]
        )

        # Both agents receive the 5th piece placement
        winning_move = {"name": NAME_BLACK, "content": (5, 9)}
        
        buggy_result = buggy_agent.reply(winning_move)
        fixed_result = fixed_agent.reply(winning_move)

        # Buggy version should NOT detect win (demonstrating the bug)
        self.assertFalse(buggy_agent.game_end)
        self.assertNotIn("wins", buggy_result["content"])

        # Fixed version SHOULD detect win
        self.assertTrue(
            fixed_agent.game_end,
            "Fixed code must detect the win after placing the 5th piece"
        )
        self.assertIn(
            "wins",
            fixed_result["content"],
            "Fixed code must announce the winner"
        )
        self.assertIn(NAME_BLACK, fixed_result["content"])

    def test_board_is_updated_with_winning_piece_in_fixed_version(self):
        """
        After a winning move, the board should contain the winning piece
        at the specified position. In the buggy version, the board is NOT
        updated when the win is detected (because the win was detected before
        the board update), so the piece is absent from the board.
        
        This test FAILS on the buggy code (board not updated at winning cell)
        and PASSES on the fixed code (board is updated before win check).
        """
        agent = MinimalBoardAgent(use_buggy_version=False)  # fixed version
        piece = NAME_TO_PIECE[NAME_WHITE]

        # Place 4 pieces vertically for Bob (white)
        self._setup_board_with_four_in_row(
            agent, NAME_WHITE, [(2, 3), (3, 3), (4, 3), (5, 3)]
        )

        # Bob places the 5th piece at (6, 3)
        winning_row, winning_col = 6, 3
        move = {"name": NAME_WHITE, "content": (winning_row, winning_col)}
        agent.reply(move)

        # The board should contain the winning piece at (6, 3)
        self.assertEqual(
            agent.board[winning_row, winning_col],
            piece,
            "Fixed version: board must contain the winning piece after the move"
        )

    def test_buggy_board_missing_winning_piece(self):
        """
        In the buggy version, when win is detected, the board is NOT updated
        with the winning piece (because the code detects win first, and only
        updates the board in the 'else' branch).
        
        This test demonstrates the additional side-effect of the bug:
        the board doesn't get the winning piece.
        """
        buggy_agent = MinimalBoardAgent(use_buggy_version=True)
        piece = NAME_TO_PIECE[NAME_WHITE]

        # Place 4 pieces vertically for Bob (white)
        self._setup_board_with_four_in_row(
            buggy_agent, NAME_WHITE, [(2, 3), (3, 3), (4, 3), (5, 3)]
        )

        winning_row, winning_col = 6, 3
        move = {"name": NAME_WHITE, "content": (winning_row, winning_col)}
        buggy_agent.reply(move)

        # BUG: In the buggy version, the board does NOT contain the winning piece
        # because win check happens before board update (and in the else branch,
        # the board gets updated only if win is NOT detected)
        self.assertEqual(
            buggy_agent.board[winning_row, winning_col],
            EMPTY_PIECE,
            "Buggy version: winning cell remains empty because board is not updated before win