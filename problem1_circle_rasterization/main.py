import tkinter as tk
from tkinter import ttk
import math

from common.grid_model import GridModel
from common.coordinate_mapper import CoordinateMapper

from problem1_circle_rasterization.circle_rasterizer import (
    CircleRasterizer
)


class CircleRasterizationApplication:
    """Interactive circle rasterization application."""

    WINDOW_TITLE = "Articulus - Circle Rasterization"

    WINDOW_WIDTH = 1000
    WINDOW_HEIGHT = 800

    BACKGROUND_COLOR = "#FFFFFF"
    GRID_COLOR = "#999999"
    SELECTED_COLOR = "#1976D2"
    ORIGINAL_CIRCLE_COLOR = "#1565C0"
    BOUNDARY_COLOR = "#E53935"

    NORMAL_POINT_SIZE = 3
    SELECTED_POINT_SIZE = 5

    ORIGINAL_LINE_WIDTH = 4
    BOUNDARY_LINE_WIDTH = 1

    def __init__(self, root):

        self.root = root

        self.root.title(self.WINDOW_TITLE)

        self.root.geometry(
            f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}"
        )

        self.root.minsize(550, 450)

        # Shared grid.
        self.grid_model = GridModel()

        # Shared coordinate mapping.
        self.coordinate_mapper = CoordinateMapper(
            rows=GridModel.ROWS,
            columns=GridModel.COLUMNS
        )

        # Circle drawing state.
        self.is_dragging = False

        self.circle_center = None
        self.circle_radius = 0.0

        self.final_circle = False

        self.inner_radius = None
        self.outer_radius = None

        self.selected_points = []

        self._create_interface()

        self.canvas.bind(
            "<Configure>",
            self._on_canvas_resize
        )

        self.canvas.bind(
            "<Button-1>",
            self._on_mouse_down
        )

        self.canvas.bind(
            "<B1-Motion>",
            self._on_mouse_drag
        )

        self.canvas.bind(
            "<ButtonRelease-1>",
            self._on_mouse_release
        )

        self.render()

    def _create_interface(self):
        """Create the application interface."""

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
            text="Circle Rasterization",
            font=("Arial", 19, "bold")
        )

        title.pack(pady=(0, 6))

        description = ttk.Label(
            main_frame,
            text=(
                "Press and hold the left mouse button, "
                "drag to draw a circle, and release."
            )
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
            text="Ready | Selected Points: 0"
        )

        self.status_label.pack(side=tk.LEFT)

        reset_button = ttk.Button(
            control_frame,
            text="Reset",
            command=self.reset
        )

        reset_button.pack(side=tk.RIGHT)

    def _on_canvas_resize(self, event):
        """Update grid mapping after resizing."""

        self.coordinate_mapper.update_canvas_size(
            event.width,
            event.height
        )

        self.render()

    def _on_mouse_down(self, event):
        """
        Capture the exact mouse position as circle center.

        A new drawing operation clears previous results.
        """

        self.reset()

        self.circle_center = (
            float(event.x),
            float(event.y)
        )

        self.circle_radius = 0.0

        self.is_dragging = True

        self.final_circle = False

        self.render()

    def _on_mouse_drag(self, event):
        """Update circle radius continuously while dragging."""

        if not self.is_dragging:
            return

        cx, cy = self.circle_center

        self.circle_radius = math.hypot(
            event.x - cx,
            event.y - cy
        )

        self.render()

    def _on_mouse_release(self, event):
        """Finalize circle and perform rasterization."""

        if not self.is_dragging:
            return

        self.is_dragging = False

        cx, cy = self.circle_center

        self.circle_radius = math.hypot(
            event.x - cx,
            event.y - cy
        )

        # Zero-radius circles have no usable circumference.
        if self.circle_radius <= 0:
            self.final_circle = False
            self.render()
            return

        # Perform circle rasterization.
        result = CircleRasterizer.rasterize(
            center=self.circle_center,
            radius=self.circle_radius,
            grid_points=self.grid_model.get_all_points(),
            coordinate_mapper=self.coordinate_mapper
        )

        self.selected_points = result.selected_points

        # Reset all previous selection states.
        self.grid_model.reset()

        # Mark rasterized grid points as selected.
        for row, column in self.selected_points:

            self.grid_model.toggle_selection(
                row,
                column
            )

        self.inner_radius = result.inner_radius
        self.outer_radius = result.outer_radius

        self.final_circle = True

        self.render()

    def _draw_circle(
        self,
        center,
        radius,
        color,
        line_width,
        dash=None
    ):
        """Draw a circle using the Tkinter Canvas."""

        if center is None or radius is None:
            return

        if radius <= 0:
            return

        cx, cy = center

        self.canvas.create_oval(
            cx - radius,
            cy - radius,
            cx + radius,
            cy + radius,
            outline=color,
            width=line_width,
            dash=dash
        )

    def _draw_grid(self):
        """Draw all 400 grid points."""

        for point in self.grid_model.get_all_points():

            x, y = self.coordinate_mapper.grid_to_canvas(
                point.row,
                point.column
            )

            if point.selected:

                color = self.SELECTED_COLOR

                point_size = self.SELECTED_POINT_SIZE

            else:

                color = self.GRID_COLOR

                point_size = self.NORMAL_POINT_SIZE

            self.canvas.create_oval(
                x - point_size,
                y - point_size,
                x + point_size,
                y + point_size,
                fill=color,
                outline=color
            )

    def _draw_circles(self):
        """Draw preview or finalized circle boundaries."""

        if self.circle_center is None:
            return

        if self.is_dragging:

            # Temporary preview while dragging.
            self._draw_circle(
                center=self.circle_center,
                radius=self.circle_radius,
                color=self.ORIGINAL_CIRCLE_COLOR,
                line_width=2,
                dash=(5, 3)
            )

            return

        if not self.final_circle:
            return

        # Original user-defined circle.
        self._draw_circle(
            center=self.circle_center,
            radius=self.circle_radius,
            color=self.ORIGINAL_CIRCLE_COLOR,
            line_width=self.ORIGINAL_LINE_WIDTH
        )

        # Inner boundary.
        self._draw_circle(
            center=self.circle_center,
            radius=self.inner_radius,
            color=self.BOUNDARY_COLOR,
            line_width=self.BOUNDARY_LINE_WIDTH
        )

        # Outer boundary.
        self._draw_circle(
            center=self.circle_center,
            radius=self.outer_radius,
            color=self.BOUNDARY_COLOR,
            line_width=self.BOUNDARY_LINE_WIDTH
        )

    def render(self):
        """Render grid, circles and status."""

        if not hasattr(self, "canvas"):
            return

        self.canvas.delete("all")

        # Draw the circles before the grid points.
        self._draw_circles()

        self._draw_grid()

        selected_count = len(
            self.grid_model.get_selected_points()
        )

        if self.is_dragging:

            status = (
                f"Drawing | Radius: {self.circle_radius:.2f} px"
            )

        elif self.final_circle:

            status = (
                f"Completed | Radius: {self.circle_radius:.2f} px "
                f"| Selected Points: {selected_count}"
            )

        else:

            status = "Ready | Selected Points: 0"

        self.status_label.config(text=status)

    def reset(self):
        """Clear all previous circle and selection data."""

        self.grid_model.reset()

        self.circle_center = None
        self.circle_radius = 0.0

        self.is_dragging = False
        self.final_circle = False

        self.inner_radius = None
        self.outer_radius = None

        self.selected_points = []

        self.render()


def main():

    root = tk.Tk()

    application = CircleRasterizationApplication(root)

    root.mainloop()


if __name__ == "__main__":
    main()