import os

from paths import data_dir


class GameStats:
    """Track statistics for Alien Invasion."""

    def __init__(self, ai_game):
        """Initialize statistics."""
        self.settings = ai_game.settings
        self.reset_stats()

        # High score should never be reset; load it from file.
        self.high_score = self._read_high_score()

    def _read_high_score(self):
        """Read the high score from file, or return 0 if unavailable."""
        path = os.path.join(data_dir(), "high_score.txt")
        if not os.path.exists(path):
            return 0
        try:
            with open(path, 'r') as f:
                return int(f.read())
        except (ValueError, OSError):
            return 0

    def save_high_score(self):
        """Write the current high score to file."""
        path = os.path.join(data_dir(), "high_score.txt")
        with open(path, 'w') as f:
            f.write(str(self.high_score))

    def reset_stats(self):
        """Initialize statistics that can change during the game."""
        self.ships_left = self.settings.ship_limit
        self.score = 0
        self.level = 1