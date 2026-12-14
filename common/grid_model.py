from dataclasses import dataclass


@dataclass
class GridPoint:
    """Represents one logical point in the grid."""

    row: int
    column: int
    selected: bool = False


class GridModel:
    """Stores and manages the 20x20 grid."""

    ROWS = 20
    COLUMNS = 20

    def __init__(self):
        self.points = []
        self._create_grid()

    def _create_grid(self):
        """Generate exactly 400 grid points."""

        self.points.clear()

        for row in range(self.ROWS):
            for column in range(self.COLUMNS):
                point = GridPoint(
                    row=row,
                    column=column
                )

                self.points.append(point)

    def get_all_points(self):
        """Return all grid points."""

        return self.points

    def get_point(self, row, column):
        """Retrieve a point using its row and column."""

        if not (0 <= row < self.ROWS):
            return None

        if not (0 <= column < self.COLUMNS):
            return None

        index = row * self.COLUMNS + column
        return self.points[index]

    def toggle_selection(self, row, column):
        """Select or deselect a grid point."""

        point = self.get_point(row, column)

        if point is None:
            return False

        point.selected = not point.selected
        return True

    def get_selected_points(self):
        """Return only the selected grid points."""

        return [
            point
            for point in self.points
            if point.selected
        ]

    def reset(self):
        """Restore all points to their initial state."""

        for point in self.points:
            point.selected = False

    def get_point_count(self):
        """Return the total number of grid points."""

        return len(self.points)