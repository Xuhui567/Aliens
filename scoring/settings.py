class Settings:
    """A class to store all settings for Alien Invasion."""

    def __init__(self):
        """Initialize the game's static settings."""
        # Screen settings
        self.screen_width = 1200
        self.screen_height = 800
        self.bg_color = (135, 206, 250)

        # Ship settings
        self.ship_limit = 3

        # Bullet settings
        self.bullet_width = 3
        self.bullet_height = 15
        self.bullet_color = (255, 0, 0)  # 红色
        self.bullets_allowed = 10
        # self.bullet_width = 300
        # self.bullet_height = 15
        # self.bullet_color = (60, 60, 60)
        # self.bullets_allowed = 30

        # Alien settings
        self.fleet_drop_speed = 10

        # How quickly the game speeds up
        self.speedup_scale = 1.1
        # How quickly the alien point values increase
        self.score_scale = 1.5

        # Difficulty: 1 = easy, 2 = normal, 3 = hard.
        self.difficulty = 2

        self.initialize_dynamic_settings()

    def initialize_dynamic_settings(self):
        """Initialize settings that change throughout the game."""
        self.ship_speed = 1.5
        self.bullet_speed = 15

        # Difficulty controls the alien speed and score multiplier.
        if self.difficulty == 1:
            self.alien_speed = 0.5
            self.score_multiplier = 0.5
        elif self.difficulty == 3:
            self.alien_speed = 1.8
            self.score_multiplier = 2.0
        else:
            self.alien_speed = 1.0
            self.score_multiplier = 1.0

        # fleet_direction of 1 represents right; -1 represents left.
        self.fleet_direction = 1

        # Scoring settings
        self.alien_points = 50

    def increase_speed(self):
        """Increase speed settings and alien point values."""
        self.ship_speed *= self.speedup_scale
        self.bullet_speed *= self.speedup_scale
        self.alien_speed *= self.speedup_scale

        self.alien_points = int(self.alien_points * self.score_scale)