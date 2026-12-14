import sys
import ctypes
from time import sleep

import pygame

from settings import Settings
from game_stats import GameStats
from scoreboard import Scoreboard, _load_font
from button import Button
from ship import Ship
from bullet import Bullet
from alien import Alien


def _force_english_input():
    """On Windows, disable the IME and switch to English keyboard layout."""
    if sys.platform == "win32":
        try:
            ctypes.windll.imm32.ImmDisableIME(0xFFFFFFFF)
            ctypes.windll.user32.LoadKeyboardLayoutW("00000409", 0x00000001)
        except Exception:
            pass


class AlienInvasion:
    """Overall class to manage game assets and behavior."""

    def __init__(self):
        """Initialize the game, and create game resources."""
        pygame.init()
        _force_english_input()
        self.clock = pygame.time.Clock()
        self.settings = Settings()

        self.screen = pygame.display.set_mode(
            (self.settings.screen_width, self.settings.screen_height))
        pygame.display.set_caption("外星人入侵 - 张三 20240101")
        self.screen_rect = self.screen.get_rect()

        # Create an instance to store game statistics,
        #   and create a scoreboard.
        self.stats = GameStats(self)
        self.sb = Scoreboard(self)

        self.ship = Ship(self)
        self.bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()

        self._create_fleet()

        # Start Alien Invasion in an inactive state.
        self.game_active = False

        # Make the Play button.
        self.play_button = Button(self, "Play")

        # Difficulty menu (grouped with the Play button) and start banner.
        self.difficulty_font = _load_font(36)
        self.difficulty_names = {1: "简单", 2: "普通", 3: "困难"}
        self._prep_difficulty_displays()
        self.difficulty_show_end = 0

        # Restart button shown during gameplay.
        self.restart_button = Button(self, "重新开始")
        self.restart_button.rect.right = self.screen_rect.right - 20
        self.restart_button.rect.bottom = self.screen_rect.bottom - 20
        self.restart_button.msg_image_rect.center = self.restart_button.rect.center

        # Pause state and pause message.
        self.paused = False
        self.pause_font = pygame.font.Font(None, 72)
        self.pause_image = self.pause_font.render("PAUSED", True, (30, 30, 30),
                self.settings.bg_color)
        self.pause_rect = self.pause_image.get_rect()
        self.pause_rect.center = self.screen.get_rect().center

    def run_game(self):
        """Start the main loop for the game."""
        while True:
            self._check_events()

            if self.game_active and not self.paused:
                self.ship.update()
                self._update_bullets()
                self._update_aliens()

            self._update_screen()
            self.clock.tick(60)

    def _check_events(self):
        """Respond to keypresses and mouse events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.stats.save_high_score()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                self._check_keydown_events(event)
            elif event.type == pygame.KEYUP:
                self._check_keyup_events(event)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                self._check_play_button(mouse_pos)
                self._check_restart_button(mouse_pos)

    def _check_play_button(self, mouse_pos):
        """Start a new game when the player clicks Play."""
        if self.play_button.rect.collidepoint(mouse_pos) and not self.game_active:
            self._start_new_game()

    def _check_restart_button(self, mouse_pos):
        """Restart the game when the player clicks Restart."""
        if self.game_active and self.restart_button.rect.collidepoint(mouse_pos):
            self._start_new_game()

    def _start_new_game(self):
        """Reset the game to a fresh state and start playing."""
        self.settings.initialize_dynamic_settings()

        self.stats.reset_stats()
        self.sb.prep_score()
        self.sb.prep_level()
        self.sb.prep_ships()
        self.game_active = True
        self.paused = False
        self.difficulty_show_end = pygame.time.get_ticks() + 3000

        self.bullets.empty()
        self.aliens.empty()

        self._create_fleet()
        self.ship.center_ship()

        # Show the mouse cursor so the restart button is clickable.
        pygame.mouse.set_visible(True)

    def _set_difficulty(self, level):
        """Switch the game difficulty before the game starts."""
        self.settings.difficulty = level
        self.settings.initialize_dynamic_settings()
        self._prep_difficulty_displays()
        print(f"当前难度：{self.difficulty_names[level]}")

    def _prep_difficulty_displays(self):
        """Render the difficulty menu text and the in-game start banner."""
        name = self.difficulty_names.get(self.settings.difficulty, "普通")

        self.difficulty_image = self.difficulty_font.render(
                f"难度：{name}（按 1/2/3 切换）", True, (30, 30, 30))
        self.difficulty_rect = self.difficulty_image.get_rect()
        self.difficulty_rect.centerx = self.play_button.rect.centerx
        self.difficulty_rect.top = self.play_button.rect.bottom + 15

        self.menu_box = self.play_button.rect.union(self.difficulty_rect)
        self.menu_box = self.menu_box.inflate(60, 30)

        self.banner_image = self.difficulty_font.render(
                f"难度：{name}", True, (255, 255, 255), (30, 30, 30))
        self.banner_rect = self.banner_image.get_rect()
        self.banner_rect.center = self.screen_rect.center

    def _draw_menu_box(self):
        """Draw the menu box that groups the Play button and difficulty."""
        pygame.draw.rect(self.screen, (255, 255, 255), self.menu_box)
        pygame.draw.rect(self.screen, (30, 30, 30), self.menu_box, 3)
        self.play_button.draw_button()
        self.screen.blit(self.difficulty_image, self.difficulty_rect)

    def _draw_difficulty_banner(self):
        """Draw the difficulty banner shown briefly at game start."""
        self.screen.blit(self.banner_image, self.banner_rect)

    def _check_keydown_events(self, event):
        """Respond to keypresses."""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = True
        elif event.key == pygame.K_q:
            self.stats.save_high_score()
            sys.exit()
        elif event.key == pygame.K_UP:
            self.ship.moving_up = True
        elif event.key == pygame.K_DOWN:
            self.ship.moving_down = True
        elif event.key == pygame.K_1 and not self.game_active:
            self._set_difficulty(1)
        elif event.key == pygame.K_2 and not self.game_active:
            self._set_difficulty(2)
        elif event.key == pygame.K_3 and not self.game_active:
            self._set_difficulty(3)
        elif event.key == pygame.K_p:
            if self.game_active:
                self.paused = not self.paused
        elif event.key == pygame.K_SPACE:
            self._fire_bullet()

    def _check_keyup_events(self, event):
        """Respond to key releases."""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = False
        elif event.key == pygame.K_UP:
            self.ship.moving_up = False
        elif event.key == pygame.K_DOWN:
            self.ship.moving_down = False

    def _fire_bullet(self):
        """Create a new bullet and add it to the bullets group."""
        if len(self.bullets) < self.settings.bullets_allowed:
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)

    def _update_bullets(self):
        """Update position of bullets and get rid of old bullets."""
        # Update bullet positions.
        self.bullets.update()

        # Get rid of bullets that have disappeared.
        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)

        self._check_bullet_alien_collisions()

    def _check_bullet_alien_collisions(self):
        """Respond to bullet-alien collisions."""
        # Remove any bullets and aliens that have collided.
        collisions = pygame.sprite.groupcollide(
                self.bullets, self.aliens, True, True)

        if collisions:
            for aliens in collisions.values():
                points = int(self.settings.alien_points * self.settings.score_multiplier)
                self.stats.score += points * len(aliens)
            self.sb.prep_score()
            self.sb.check_high_score()

        if not self.aliens:
            # Destroy existing bullets and create new fleet.
            self.bullets.empty()
            self._create_fleet()
            self.settings.increase_speed()

            # Increase level.
            self.stats.level += 1
            self.sb.prep_level()

    def _ship_hit(self):
        """Respond to the ship being hit by an alien."""
        if self.stats.ships_left > 0:
            # Decrement ships_left, and update scoreboard.
            self.stats.ships_left -= 1
            self.sb.prep_ships()

            # Get rid of any remaining bullets and aliens.
            self.bullets.empty()
            self.aliens.empty()

            # Create a new fleet and center the ship.
            self._create_fleet()
            self.ship.center_ship()

            # Pause.
            sleep(0.5)
        else:
            self.game_active = False
            pygame.mouse.set_visible(True)

    def _update_aliens(self):
        """Check if the fleet is at an edge, then update positions."""
        self._check_fleet_edges()
        self.aliens.update()

        # Look for alien-ship collisions.
        if pygame.sprite.spritecollideany(self.ship, self.aliens):
            self._ship_hit()

        # Look for aliens hitting the bottom of the screen.
        self._check_aliens_bottom()

    def _check_aliens_bottom(self):
        """Check if any aliens have reached the bottom of the screen."""
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= self.settings.screen_height:
                # Treat this the same as if the ship got hit.
                self._ship_hit()
                break

    def _create_fleet(self):
        """Create the fleet of aliens."""
        # Create an alien and keep adding aliens until there's no room left.
        # Spacing between aliens is one alien width and one alien height.
        alien = Alien(self)
        alien_width, alien_height = alien.rect.size

        current_x, current_y = alien_width, alien_height
        while current_y < (self.settings.screen_height - 3 * alien_height):
            while current_x < (self.settings.screen_width - 2 * alien_width):
                self._create_alien(current_x, current_y)
                current_x += 2 * alien_width

            # Finished a row; reset x value, and increment y value.
            current_x = alien_width
            current_y += 2 * alien_height

    def _create_alien(self, x_position, y_position):
        """Create an alien and place it in the fleet."""
        new_alien = Alien(self)
        new_alien.x = x_position
        new_alien.rect.x = x_position
        new_alien.rect.y = y_position
        self.aliens.add(new_alien)

    def _check_fleet_edges(self):
        """Respond appropriately if any aliens have reached an edge."""
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self._change_fleet_direction()
                break

    def _change_fleet_direction(self):
        """Drop the entire fleet and change the fleet's direction."""
        for alien in self.aliens.sprites():
            alien.rect.y += self.settings.fleet_drop_speed
        self.settings.fleet_direction *= -1

    def _update_screen(self):
        """Update images on the screen, and flip to the new screen."""
        self.screen.fill(self.settings.bg_color)
        for bullet in self.bullets.sprites():
            bullet.draw_bullet()
        self.ship.blitme()
        self.aliens.draw(self.screen)

        # Draw the score information.
        self.sb.show_score()

        # Draw the menu (Play button + difficulty) if inactive; otherwise
        # show the restart button and the start-of-game difficulty banner.
        if not self.game_active:
            self._draw_menu_box()
        else:
            self.restart_button.draw_button()
            if pygame.time.get_ticks() < self.difficulty_show_end:
                self._draw_difficulty_banner()

        # Draw the pause message if the game is paused.
        if self.paused:
            self.screen.blit(self.pause_image, self.pause_rect)

        pygame.display.flip()


if __name__ == '__main__':
    # Make a game instance, and run the game.
    ai = AlienInvasion()
    ai.run_game()

#python alien_invasion.py

