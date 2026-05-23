from __future__ import annotations

import os
from pathlib import Path
import time

import pygame

from src.file_layout import BOARD_MARGIN, DEFAULT_CELL_SIZE
from src.gomoku_board import BLACK, BoardState, WHITE

BOARD_COLOR = (226, 193, 128)
GRID_COLOR = (70, 48, 24)
HIGHLIGHT_COLOR = (220, 85, 65)
LABEL_COLOR = (30, 30, 30)
SHADOW_COLOR = (0, 0, 0, 60)


class BoardRenderer:
    def __init__(self, board_size: int, cell_size: int = DEFAULT_CELL_SIZE, preview: bool = False) -> None:
        self.board_size = board_size
        self.cell_size = cell_size
        self.preview = preview
        self.surface_size = (BOARD_MARGIN * 2) + (cell_size * (board_size - 1))
        self.window_size = self.surface_size + 120
        self._display = None
        self._surface = None
        self._font = None
        self._small_font = None
        self._init_pygame()

    def export_frame(
        self,
        board: BoardState,
        target_path: Path,
        game_label: str,
        step_label: str,
        status_label: str,
    ) -> None:
        surface = self._render_surface(board, game_label, step_label, status_label)
        pygame.image.save_extended(surface, str(target_path))
        if self.preview and self._display is not None:
            self._display.blit(surface, (0, 0))
            pygame.display.flip()

    def close(self) -> None:
        pygame.quit()

    def maybe_pause(self, delay_seconds: float) -> None:
        if delay_seconds > 0:
            time.sleep(delay_seconds)

    def _init_pygame(self) -> None:
        if not self.preview and "SDL_VIDEODRIVER" not in os.environ:
            os.environ["SDL_VIDEODRIVER"] = "dummy"
        pygame.init()
        pygame.font.init()
        self._font = pygame.font.Font(None, 28)
        self._small_font = pygame.font.Font(None, 22)
        self._surface = pygame.Surface((self.window_size, self.window_size))
        if self.preview:
            self._display = pygame.display.set_mode((self.window_size, self.window_size))
            pygame.display.set_caption("Gomoku Minimax Duel")

    def _render_surface(
        self,
        board: BoardState,
        game_label: str,
        step_label: str,
        status_label: str,
    ) -> pygame.Surface:
        assert self._surface is not None
        assert self._font is not None
        assert self._small_font is not None

        self._surface.fill((241, 233, 214))
        board_rect = pygame.Rect(40, 40, self.surface_size, self.surface_size)
        pygame.draw.rect(self._surface, BOARD_COLOR, board_rect, border_radius=14)
        pygame.draw.rect(self._surface, GRID_COLOR, board_rect, width=3, border_radius=14)

        start = 40 + BOARD_MARGIN
        end = 40 + self.surface_size - BOARD_MARGIN
        for index in range(self.board_size):
            offset = start + (index * self.cell_size)
            pygame.draw.line(self._surface, GRID_COLOR, (start, offset), (end, offset), 2)
            pygame.draw.line(self._surface, GRID_COLOR, (offset, start), (offset, end), 2)

        for row in range(self.board_size):
            for col in range(self.board_size):
                if board.grid[row][col] == 0:
                    continue
                center = (
                    start + (col * self.cell_size),
                    start + (row * self.cell_size),
                )
                self._draw_piece(center, board.grid[row][col])

        if board.last_move is not None:
            last_row, last_col = board.last_move
            center = (
                start + (last_col * self.cell_size),
                start + (last_row * self.cell_size),
            )
            pygame.draw.circle(self._surface, HIGHLIGHT_COLOR, center, self.cell_size // 5, width=3)

        title = self._font.render(f"{game_label} · {step_label}", True, LABEL_COLOR)
        subtitle = self._small_font.render(status_label, True, LABEL_COLOR)
        self._surface.blit(title, (46, self.surface_size + 54))
        self._surface.blit(subtitle, (46, self.surface_size + 82))
        return self._surface

    def _draw_piece(self, center: tuple[int, int], player: int) -> None:
        assert self._surface is not None
        shadow_surface = pygame.Surface((self.cell_size, self.cell_size), pygame.SRCALPHA)
        pygame.draw.circle(
            shadow_surface,
            SHADOW_COLOR,
            (self.cell_size // 2, self.cell_size // 2),
            self.cell_size // 2 - 4,
        )
        self._surface.blit(
            shadow_surface,
            (center[0] - self.cell_size // 2 + 2, center[1] - self.cell_size // 2 + 3),
        )
        piece_color = (32, 32, 32) if player == BLACK else (245, 245, 245)
        outline = (240, 240, 240) if player == BLACK else (90, 90, 90)
        pygame.draw.circle(self._surface, piece_color, center, self.cell_size // 2 - 4)
        pygame.draw.circle(self._surface, outline, center, self.cell_size // 2 - 4, width=2)
