import math


class CoordinateMapper:
    """Converts logical grid coordinates into canvas coordinates."""

    def __init__(self, rows=20, columns=20, margin=55):

        self.rows = rows
        self.columns = columns
        self.margin = margin

        self.canvas_width = 800
        self.canvas_height = 700

        self.spacing = 1
        self.start_x = 0
        self.start_y = 0

        self._calculate_layout()

    def update_canvas_size(self, width, height):
        """Update coordinate mapping after window resizing."""

        self.canvas_width = max(1, width)
        self.canvas_height = max(1, height)

        self._calculate_layout()

    def _calculate_layout(self):
        """Calculate centered grid layout with equal spacing."""

        available_width = max(
            1,
            self.canvas_width - 2 * self.margin
        )

        available_height = max(
            1,
            self.canvas_height - 2 * self.margin
        )

        horizontal_spacing = (
            available_width / (self.columns - 1)
        )

        vertical_spacing = (
            available_height / (self.rows - 1)
        )

        # Use identical spacing in both directions.
        self.spacing = min(
            horizontal_spacing,
            vertical_spacing
        )

        grid_width = (self.columns - 1) * self.spacing
        grid_height = (self.rows - 1) * self.spacing

        # Center the grid horizontally and vertically.
        self.start_x = (
            self.canvas_width - grid_width
        ) / 2

        self.start_y = (
            self.canvas_height - grid_height
        ) / 2

    def grid_to_canvas(self, row, column):
        """Convert row and column into canvas pixel coordinates."""

        x = self.start_x + column * self.spacing
        y = self.start_y + row * self.spacing

        return x, y

    def canvas_to_nearest_grid(self, mouse_x, mouse_y):
        """
        Find the nearest grid point to a mouse position.

        Returns:
            (row, column) if the click is close enough.
            None otherwise.
        """

        nearest_point = None
        minimum_distance = float("inf")

        for row in range(self.rows):
            for column in range(self.columns):

                point_x, point_y = self.grid_to_canvas(
                    row,
                    column
                )

                distance = math.hypot(
                    mouse_x - point_x,
                    mouse_y - point_y
                )

                if distance < minimum_distance:
                    minimum_distance = distance

                    nearest_point = (
                        row,
                        column
                    )

        # Reject clicks far away from grid points.
        selection_threshold = self.spacing * 0.45

        if minimum_distance <= selection_threshold:
            return nearest_point

        return None