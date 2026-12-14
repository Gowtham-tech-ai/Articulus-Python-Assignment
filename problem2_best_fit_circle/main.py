import tkinter as tk
from tkinter import ttk

from common.grid_model import GridModel
from common.coordinate_mapper import CoordinateMapper

from problem2_best_fit_circle.circle_fitter import (
    CircleFitter,
    CircleFitError
)


class BestFitCircleApplication:
    """Interactive best-fit circle application."""

    WINDOW_TITLE = "Articulus - Best-Fit Circle"

    WINDOW_WIDTH = 1000
    WINDOW_HEIGHT = 800

    BACKGROUND_COLOR = "#FFFFFF"
    GRID_COLOR = "#999999"
    SELECTED_COLOR = "#1976D2"
    FITTED_CIRCLE_COLOR = "#E53935"

    NORMAL_POINT_SIZE = 3
    SELECTED_POINT_SIZE = 5

    CIRCLE_LINE_WIDTH = 3

    def __init__(self, root):

        self.root = root

        self.root.title(self.WINDOW_TITLE)

        self.root.geometry(
            f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}"
        )

        self.root.minsize(550, 450)

        # Shared grid model.
        self.grid_model = GridModel()

        # Shared coordinate mapper.
        self.coordinate_mapper = CoordinateMapper(
            rows=GridModel.ROWS,
            columns=GridModel.COLUMNS
        )

        # Best-fit circle state.
        self.fitted_circle = None

        self.status_message = (
            "Select grid points | Press G to fit | C to clear"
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

        # Keyboard controls.
        self.root.bind_all(
            "<KeyPress>",
            self._on_key_press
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
            text="Best-Fit Circle",
            font=("Arial", 19, "bold")
        )

        title.pack(pady=(0, 6))

        description = ttk.Label(
            main_frame,
            text=(
                "Select points using the mouse | "
                "Press G to generate | C to clear"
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
            text=self.status_message
        )

        self.status_label.pack(side=tk.LEFT)

        clear_button = ttk.Button(
            control_frame,
            text="Clear (C)",
            command=self.reset
        )

        clear_button.pack(side=tk.RIGHT)

        fit_button = ttk.Button(
            control_frame,
            text="Generate (G)",
            command=self.generate_circle
        )

        fit_button.pack(
            side=tk.RIGHT,
            padx=(0, 8)
        )

    def _on_canvas_resize(self, event):
        """Update grid positions after resizing."""

        self.coordinate_mapper.update_canvas_size(
            event.width,
            event.height
        )

        self.render()

    def _on_mouse_click(self, event):
        """Select or deselect the nearest grid point."""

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

        # A previous fit becomes outdated when input changes.
        self.fitted_circle = None

        selected_count = len(
            self.grid_model.get_selected_points()
        )

        self.status_message = (
            f"Selected points: {selected_count} | "
            "Press G to calculate"
        )

        self.render()

    def _on_key_press(self, event):
        """Handle G and C keyboard controls."""

        key = event.keysym.lower()

        if key == "g":
            self.generate_circle()

        elif key == "c":
            self.reset()

    def generate_circle(self):
        """Calculate and display the best-fit circle."""

        selected_points = (
            self.grid_model.get_selected_points()
        )

        if len(selected_points) < 3:

            self.fitted_circle = None

            self.status_message = (
                "Insufficient points: select at least 3 unique points"
            )

            self.render()

            return

        # Convert logical grid coordinates into canvas pixels.
        coordinates = [
            self.coordinate_mapper.grid_to_canvas(
                point.row,
                point.column
            )
            for point in selected_points
        ]

        try:

            result = CircleFitter.fit(coordinates)

            self.fitted_circle = result

            self.status_message = (
                f"Circle generated | "
                f"Center: ({result.center_x:.2f}, "
                f"{result.center_y:.2f}) | "
                f"Radius: {result.radius:.2f} px"
            )

        except CircleFitError as error:

            self.fitted_circle = None

            self.status_message = (
                f"Cannot fit circle: {error}"
            )

        self.render()

    def reset(self):
        """Clear all selected points and fitted results."""

        self.grid_model.reset()

        self.fitted_circle = None

        self.status_message = (
            "Grid cleared | Select points to begin"
        )

        self.render()

    def _draw_grid(self):
        """Draw the 400 grid points."""

        for point in self.grid_model.get_all_points():

            x, y = self.coordinate_mapper.grid_to_canvas(
                point.row,
                point.column
            )

            if point.selected:

                color = self.SELECTED_COLOR
                size = self.SELECTED_POINT_SIZE

            else:

                color = self.GRID_COLOR
                size = self.NORMAL_POINT_SIZE

            self.canvas.create_oval(
                x - size,
                y - size,
                x + size,
                y + size,
                fill=color,
                outline=color
            )

    def _draw_fitted_circle(self):
        """Draw the calculated best-fit circle."""

        if self.fitted_circle is None:
            return

        cx = self.fitted_circle.center_x
        cy = self.fitted_circle.center_y

        radius = self.fitted_circle.radius

        self.canvas.create_oval(
            cx - radius,
            cy - radius,
            cx + radius,
            cy + radius,
            outline=self.FITTED_CIRCLE_COLOR,
            width=self.CIRCLE_LINE_WIDTH
        )

        # Mark the calculated center.
        marker_size = 5

        self.canvas.create_oval(
            cx - marker_size,
            cy - marker_size,
            cx + marker_size,
            cy + marker_size,
            fill=self.FITTED_CIRCLE_COLOR,
            outline=self.FITTED_CIRCLE_COLOR
        )

    def render(self):
        """Render the grid and fitted circle."""

        if not hasattr(self, "canvas"):
            return

        self.canvas.delete("all")

        self._draw_fitted_circle()

        self._draw_grid()

        selected_count = len(
            self.grid_model.get_selected_points()
        )

        self.status_label.config(
            text=(
                f"{self.status_message} | "
                f"Selected: {selected_count}"
            )
        )


def main():

    root = tk.Tk()

    application = BestFitCircleApplication(root)

    root.mainloop()


if __name__ == "__main__":
    main()