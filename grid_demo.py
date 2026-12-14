import tkinter as tk
from tkinter import ttk

from common.grid_model import GridModel
from common.coordinate_mapper import CoordinateMapper


class GridApplication:

    WINDOW_TITLE = "Articulus - Shared Grid System"

    WINDOW_WIDTH = 900
    WINDOW_HEIGHT = 780

    BACKGROUND_COLOR = "#FFFFFF"
    GRID_COLOR = "#999999"
    SELECTED_COLOR = "#1976D2"

    NORMAL_POINT_SIZE = 3
    SELECTED_POINT_SIZE = 5

    def __init__(self, root):

        self.root = root

        self.root.title(self.WINDOW_TITLE)
        self.root.geometry(
            f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}"
        )

        self.root.minsize(500, 450)

        # Shared grid data.
        self.grid_model = GridModel()

        # Coordinate conversion.
        self.coordinate_mapper = CoordinateMapper(
            rows=GridModel.ROWS,
            columns=GridModel.COLUMNS
        )

        self._create_interface()

        self.canvas.bind(
            "<Configure>",
            self._on_canvas_resize
        )

        self.canvas.bind(
            "<Button-1>",
            self._on_mouse_click
        )

        self.render_grid()

    def _create_interface(self):
        """Create the main application interface."""

        main_frame = ttk.Frame(
            self.root,
            padding=15
        )

        main_frame.pack(
            fill=tk.BOTH,
            expand=True
        )

        title = ttk.Label(
            main_frame,
            text="20 x 20 Grid System",
            font=("Arial", 18, "bold")
        )

        title.pack(pady=(0, 8))

        description = ttk.Label(
            main_frame,
            text="Click a grid point to select or deselect it"
        )

        description.pack(pady=(0, 12))

        self.canvas = tk.Canvas(
            main_frame,
            background=self.BACKGROUND_COLOR,
            highlightthickness=1,
            highlightbackground="#CCCCCC"
        )

        self.canvas.pack(
            fill=tk.BOTH,
            expand=True
        )

        control_frame = ttk.Frame(main_frame)

        control_frame.pack(
            fill=tk.X,
            pady=(12, 0)
        )

        self.status_label = ttk.Label(
            control_frame,
            text="Total Points: 400 | Selected: 0"
        )

        self.status_label.pack(side=tk.LEFT)

        reset_button = ttk.Button(
            control_frame,
            text="Reset Grid",
            command=self.reset_grid
        )

        reset_button.pack(side=tk.RIGHT)

    def _on_canvas_resize(self, event):
        """Recalculate grid positions when canvas changes size."""

        self.coordinate_mapper.update_canvas_size(
            event.width,
            event.height
        )

        self.render_grid()

    def _on_mouse_click(self, event):
        """Handle grid point selection."""

        nearest_point = (
            self.coordinate_mapper.canvas_to_nearest_grid(
                event.x,
                event.y
            )
        )

        if nearest_point is None:
            return

        row, column = nearest_point

        self.grid_model.toggle_selection(
            row,
            column
        )

        self.render_grid()

    def render_grid(self):
        """Draw all 400 grid points."""

        if not hasattr(self, "canvas"):
            return

        self.canvas.delete("all")

        for point in self.grid_model.get_all_points():

            x, y = self.coordinate_mapper.grid_to_canvas(
                point.row,
                point.column
            )

            if point.selected:

                color = self.SELECTED_COLOR
                radius = self.SELECTED_POINT_SIZE

            else:

                color = self.GRID_COLOR
                radius = self.NORMAL_POINT_SIZE

            self.canvas.create_oval(
                x - radius,
                y - radius,
                x + radius,
                y + radius,
                fill=color,
                outline=color
            )

        selected_count = len(
            self.grid_model.get_selected_points()
        )

        self.status_label.config(
            text=(
                f"Total Points: {self.grid_model.get_point_count()} "
                f"| Selected: {selected_count}"
            )
        )

    def reset_grid(self):
        """Reset all grid points."""

        self.grid_model.reset()
        self.render_grid()


def main():

    root = tk.Tk()

    application = GridApplication(root)

    root.mainloop()


if __name__ == "__main__":
    main()