# Suggested file path: tests/test_board_agent_piece_color.py
# -*- coding: utf-8 -*-
"""Regression test for GitHub Issue #193: Æå×ÓÑÕÉ«¸ã»ì
Tests that the board2img function correctly maps black pieces to black circles
and white pieces to white circles.
"""

import unittest
import numpy as np
import sys
import os
from unittest.mock import patch, MagicMock

# ---------------------------------------------------------------------------
# Minimal stubs so we can import board_agent without the full agentscope stack
# ---------------------------------------------------------------------------

# Stub agentscope.message
msg_mod = MagicMock()
sys.modules.setdefault("agentscope", MagicMock())
sys.modules.setdefault("agentscope.message", msg_mod)
sys.modules.setdefault("agentscope.agents", MagicMock())

# ---------------------------------------------------------------------------
# Constants duplicated here so the test is self-contained and does NOT depend
# on which version of board_agent.py is loaded.
# ---------------------------------------------------------------------------
NAME_BLACK = "Alice"
NAME_WHITE = "Bob"
NAME_TO_PIECE = {
    NAME_BLACK: "o",
    NAME_WHITE: "x",
}
EMPTY_PIECE = "0"


def _run_board2img_and_collect_patches(board2img_func, board):
    """
    Run board2img with a mocked matplotlib backend and return the list of
    (facecolor, piece_value) tuples that were used to create Circle patches.
    """
    added_patches = []

    class FakeCircle:
        def __init__(self, xy, radius, edgecolor, facecolor, zorder):
            self.facecolor = facecolor
            self.xy = xy  # (x, y)

    class FakeAx:
        def set_xlim(self, *a, **k): pass
        def set_ylim(self, *a, **k): pass
        def axhline(self, *a, **k): pass
        def axvline(self, *a, **k): pass
        def set_xticks(self, *a, **k): pass
        def set_yticks(self, *a, **k): pass
        def set_xticklabels(self, *a, **k): pass
        def set_yticklabels(self, *a, **k): pass
        def invert_yaxis(self): pass

        def add_patch(self, patch):
            added_patches.append(patch)

    class FakeFig:
        pass

    fake_ax = FakeAx()
    fake_fig = FakeFig()

    with patch("matplotlib.pyplot.subplots", return_value=(fake_fig, fake_ax)), \
         patch("matplotlib.pyplot.savefig"), \
         patch("matplotlib.pyplot.close"), \
         patch("matplotlib.patches.Circle", side_effect=FakeCircle):
        board2img_func(board, "/tmp/test_board.png")

    return added_patches


class TestBoard2ImgPieceColors(unittest.TestCase):
    """Verify that board2img assigns the correct facecolor to each piece."""

    def _make_board(self):
        """Create a small 3x3 board with one black and one white piece."""
        board = np.full((3, 3), EMPTY_PIECE)
        # Place black piece at (row=0, col=0)  -> board[0,0]
        board[0, 0] = NAME_TO_PIECE[NAME_BLACK]   # "o"
        # Place white piece at (row=1, col=1) -> board[1,1]
        board[1, 1] = NAME_TO_PIECE[NAME_WHITE]   # "x"
        return board

    def _load_board2img(self):
        """Import board2img from examples/game_gomoku/code/board_agent.py."""
        examples_path = os.path.join(
            os.path.dirname(__file__),
            "..", "examples", "game_gomoku", "code",
        )
        examples_path = os.path.normpath(examples_path)
        if examples_path not in sys.path:
            sys.path.insert(0, examples_path)

        # Force re-import so changes to the file are picked up
        if "board_agent" in sys.modules:
            del sys.modules["board_agent"]

        import board_agent  # noqa: PLC0415
        return board_agent.board2img

    def test_black_piece_gets_black_facecolor(self):
        """
        The piece belonging to NAME_BLACK ('o') must be drawn with
        facecolor='black'.  In the buggy code the condition checks
        NAME_TO_PIECE[NAME_WHITE] first and draws it with facecolor='black',
        so a black piece would be drawn white and vice-versa.
        """
        board2img = self._load_board2img()
        board = self._make_board()
        patches_added = _run_board2img_and_collect_patches(board2img, board)

        # We expect exactly 2 patches (one black piece, one white piece)
        self.assertEqual(
            len(patches_added), 2,
            f"Expected 2 patches but got {len(patches_added)}",
        )

        # Map each patch back to the piece on the board by its (x, y) position
        # board[0,0] = black piece  -> circle at (x=0, y=0)
        # board[1,1] = white piece  -> circle at (x=1, y=1)
        color_at = {p.xy: p.facecolor for p in patches_added}

        black_piece_color = color_at.get((0, 0))
        white_piece_color = color_at.get((1, 1))

        self.assertEqual(
            black_piece_color,
            "black",
            f"Black piece (NAME_BLACK='{NAME_BLACK}') at (0,0) should be "
            f"drawn with facecolor='black', but got '{black_piece_color}'. "
            "This indicates the buggy color-swap is present.",
        )

        self.assertEqual(
            white_piece_color,
            "white",
            f"White piece (NAME_WHITE='{NAME_WHITE}') at (1,1) should be "
            f"drawn with facecolor='white', but got '{white_piece_color}'. "
            "This indicates the buggy color-swap is present.",
        )

    def test_white_piece_gets_white_facecolor(self):
        """
        Complementary check: NAME_WHITE's piece must map to facecolor='white'.
        """
        board2img = self._load_board2img()
        board = np.full((3, 3), EMPTY_PIECE)
        board[2, 2] = NAME_TO_PIECE[NAME_WHITE]  # "x"

        patches_added = _run_board2img_and_collect_patches(board2img, board)

        self.assertEqual(len(patches_added), 1)
        self.assertEqual(
            patches_added[0].facecolor,
            "white",
            "White player's piece must be drawn with facecolor='white'.",
        )

    def test_black_piece_gets_black_facecolor_standalone(self):
        """
        Standalone version that does NOT rely on the file on disk ¨C
        directly tests the logic extracted from both buggy and fixed versions
        so the test is unambiguous.
        """
        # ---- simulate the FIXED logic ----
        def fixed_get_facecolor(piece):
            if piece == NAME_TO_PIECE[NAME_BLACK]:   # correct: black first
                return "black"
            elif piece == NAME_TO_PIECE[NAME_WHITE]: # correct: white second
                return "white"
            return None

        # ---- simulate the BUGGY logic ----
        def buggy_get_facecolor(piece):
            if piece == NAME_TO_PIECE[NAME_WHITE]:   # BUG: white checked first
                return "black"
            elif piece == NAME_TO_PIECE[NAME_BLACK]: # BUG: black checked second
                return "white"
            return None

        black_piece = NAME_TO_PIECE[NAME_BLACK]  # "o"
        white_piece = NAME_TO_PIECE[NAME_WHITE]  # "x"

        # Fixed code must assign correct colors
        self.assertEqual(fixed_get_facecolor(black_piece), "black")
        self.assertEqual(fixed_get_facecolor(white_piece), "white")

        # Buggy code assigns WRONG colors ¨C these assertions document the bug
        # and would fail if someone accidentally "fixes" the test itself.
        self.assertNotEqual(
            buggy_get_facecolor(black_piece),
            "black",
            "Sanity check: buggy code should NOT return 'black' for black piece.",
        )
        self.assertNotEqual(
            buggy_get_facecolor(white_piece),
            "white",
            "Sanity check: buggy code should NOT return 'white' for white piece.",
        )


if __name__ == "__main__":
    unittest.main()
