# All possible winning combinations in a Tic-Tac-Toe board.
# The board is assumed to be a flat list of 9 elements (index 0–8):
#
#  0 | 1 | 2
#  3 | 4 | 5
#  6 | 7 | 8
#
# Each sublist represents indices that form a winning line.
WINNING_COMBOS = [
    [0, 1, 2], [3, 4, 5], [6, 7, 8],  # Horizontal rows
    [0, 3, 6], [1, 4, 7], [2, 5, 8],  # Vertical columns
    [0, 4, 8], [2, 4, 6],             # Diagonals
]


def check_winner(board: list) -> str | None:
   """
    Determines the current game result.

    Args:
        board (list): A list of 9 elements representing the game board.
                      Each cell contains 'X', 'O', or '' (empty).

    Returns:
        str | None:
            - 'X' if player X wins
            - 'O' if player O wins
            - 'draw' if the board is full and no winner
            - None if the game is still ongoing
    """

    # Loop through each possible winning combination
    for combo in WINNING_COMBOS:
        # Unpack the three positions that form a potential win
        a, b, c = combo

        # Check:
        # 1. board[a] is not empty (ensures a player has played there)
        # 2. All three positions contain the same value (X or O)
        if board[a] and board[a] == board[b] == board[c]:
            # Return the winner ('X' or 'O')
            return board[a]

    # If no winner, check if the board is full (no empty cells left)
    if all(cell != '' for cell in board):
        # If full and no winner → it's a draw
        return 'draw'

    # Otherwise, the game is still ongoing
    return None