from dataclasses import dataclass
import math


@dataclass
class RasterizationResult:
    """Stores the result of circle rasterization."""

    selected_points: list
    inner_radius: float | None
    outer_radius: float | None
    tolerance: float


class CircleRasterizer:
    """Selects grid points that best represent a circle."""

    TOLERANCE_FACTOR = 0.75
    MINIMUM_SECTORS = 12
    MAXIMUM_SECTORS = 72

    @staticmethod
    def rasterize(center, radius, grid_points, coordinate_mapper):
        """
        Select representative grid points around a circle.

        Args:
            center: Exact (x, y) mouse-down position.
            radius: Final circle radius.
            grid_points: All logical grid points.
            coordinate_mapper: Shared coordinate mapper.

        Returns:
            RasterizationResult
        """

        cx, cy = center

        spacing = coordinate_mapper.spacing

        tolerance = (
            spacing * CircleRasterizer.TOLERANCE_FACTOR
        )

        # Handle zero or invalid radii safely.
        if not math.isfinite(radius) or radius <= 0:
            return RasterizationResult(
                selected_points=[],
                inner_radius=None,
                outer_radius=None,
                tolerance=tolerance
            )

        # Estimate the number of points needed around
        # the circumference based on grid spacing.
        circumference = 2 * math.pi * radius

        sector_count = round(
            circumference / spacing
        )

        sector_count = max(
            CircleRasterizer.MINIMUM_SECTORS,
            min(
                CircleRasterizer.MAXIMUM_SECTORS,
                sector_count
            )
        )

        # Store the best candidate for each sector.
        best_candidates = [None] * sector_count

        for point in grid_points:

            px, py = coordinate_mapper.grid_to_canvas(
                point.row,
                point.column
            )

            dx = px - cx
            dy = py - cy

            distance = math.hypot(dx, dy)

            radial_error = abs(distance - radius)

            # Ignore points outside the tolerance.
            if radial_error > tolerance:
                continue

            # Calculate angular position.
            angle = math.atan2(dy, dx)

            if angle < 0:
                angle += 2 * math.pi

            sector_index = int(
                (angle / (2 * math.pi)) * sector_count
            )

            sector_index = min(
                sector_index,
                sector_count - 1
            )

            candidate = (
                radial_error,
                distance,
                point.row,
                point.column
            )

            current_best = best_candidates[sector_index]

            # Keep the point with the smallest radial error.
            if (
                current_best is None
                or radial_error < current_best[0]
            ):
                best_candidates[sector_index] = candidate

        # Extract the selected points.
        selected_points = []

        selected_distances = []

        for candidate in best_candidates:

            if candidate is None:
                continue

            _, distance, row, column = candidate

            selected_points.append((row, column))
            selected_distances.append(distance)

        # Calculate inner and outer circle radii.
        if selected_distances:

            inner_radius = min(selected_distances)

            outer_radius = max(selected_distances)

        else:

            inner_radius = None
            outer_radius = None

        return RasterizationResult(
            selected_points=selected_points,
            inner_radius=inner_radius,
            outer_radius=outer_radius,
            tolerance=tolerance
        )