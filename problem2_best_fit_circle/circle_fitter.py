from dataclasses import dataclass
import math


@dataclass
class CircleFitResult:
    """Stores the calculated best-fit circle."""

    center_x: float
    center_y: float
    radius: float
    coefficients: tuple


class CircleFitError(Exception):
    """Raised when a valid circle cannot be fitted."""


class CircleFitter:
    """Algebraic least-squares circle fitting."""

    PIVOT_TOLERANCE = 1e-10

    @staticmethod
    def _solve_linear_system(matrix, values):
        """
        Solve a 3x3 system using Gaussian elimination
        with partial pivoting.
        """

        size = len(values)

        # Create an augmented matrix.
        augmented = [
            list(matrix[i]) + [values[i]]
            for i in range(size)
        ]

        for column in range(size):

            # Find the row with the largest pivot.
            pivot_row = max(
                range(column, size),
                key=lambda row: abs(
                    augmented[row][column]
                )
            )

            pivot_value = abs(
                augmented[pivot_row][column]
            )

            if pivot_value <= CircleFitter.PIVOT_TOLERANCE:
                raise CircleFitError(
                    "Points are collinear or numerically unstable."
                )

            # Swap rows when necessary.
            augmented[column], augmented[pivot_row] = (
                augmented[pivot_row],
                augmented[column]
            )

            pivot = augmented[column][column]

            # Normalize pivot row.
            for j in range(column, size + 1):
                augmented[column][j] /= pivot

            # Eliminate the current column from other rows.
            for row in range(size):

                if row == column:
                    continue

                factor = augmented[row][column]

                for j in range(column, size + 1):

                    augmented[row][j] -= (
                        factor * augmented[column][j]
                    )

        return [
            augmented[i][size]
            for i in range(size)
        ]

    @staticmethod
    def fit(points):
        """
        Calculate the algebraic least-squares best-fit circle.

        Args:
            points: Iterable of (x, y) coordinates.

        Returns:
            CircleFitResult

        Raises:
            CircleFitError for invalid or degenerate inputs.
        """

        # Convert coordinates to floating-point values.
        try:
            coordinates = [
                (float(x), float(y))
                for x, y in points
            ]
        except (TypeError, ValueError, OverflowError) as exc:
            raise CircleFitError(
                "Invalid point coordinates."
            ) from exc

        if not all(
            math.isfinite(x) and math.isfinite(y)
            for x, y in coordinates
        ):
            raise CircleFitError(
                "Point coordinates must be finite."
            )

        # Remove duplicate coordinates.
        unique_points = list(dict.fromkeys(coordinates))

        if len(unique_points) < 3:
            raise CircleFitError(
                "At least three unique points are required."
            )

        n = len(unique_points)

        # Calculate coordinate means.
        mean_x = sum(x for x, y in unique_points) / n

        mean_y = sum(y for x, y in unique_points) / n

        # Center the coordinates for better numerical stability.
        centered_points = [
            (x - mean_x, y - mean_y)
            for x, y in unique_points
        ]

        # Accumulate required summations.
        sum_u2 = 0.0
        sum_uv = 0.0
        sum_v2 = 0.0

        sum_u = 0.0
        sum_v = 0.0

        sum_uq = 0.0
        sum_vq = 0.0
        sum_q = 0.0

        for u, v in centered_points:

            q = u * u + v * v

            sum_u2 += u * u
            sum_uv += u * v
            sum_v2 += v * v

            sum_u += u
            sum_v += v

            sum_uq += u * q
            sum_vq += v * q
            sum_q += q

        # Construct the 3x3 normal-equation matrix.
        matrix = [
            [sum_u2, sum_uv, sum_u],
            [sum_uv, sum_v2, sum_v],
            [sum_u, sum_v, float(n)]
        ]

        values = [
            -sum_uq,
            -sum_vq,
            -sum_q
        ]

        # Solve for A, B and C.
        try:
            A, B, C = CircleFitter._solve_linear_system(
                matrix,
                values
            )
        except CircleFitError:
            raise

        if not all(
            math.isfinite(value)
            for value in (A, B, C)
        ):
            raise CircleFitError(
                "Circle coefficients are not finite."
            )

        # Recover center in original coordinates.
        center_x = mean_x - A / 2.0
        center_y = mean_y - B / 2.0

        # Calculate squared radius.
        radius_squared = (
            (A * A + B * B) / 4.0 - C
        )

        if not math.isfinite(radius_squared):
            raise CircleFitError(
                "Calculated radius is invalid."
            )

        if radius_squared <= 0:
            raise CircleFitError(
                "Calculated radius is not positive."
            )

        radius = math.sqrt(radius_squared)

        if not all(
            math.isfinite(value)
            for value in (center_x, center_y, radius)
        ):
            raise CircleFitError(
                "Calculated circle contains invalid values."
            )

        return CircleFitResult(
            center_x=center_x,
            center_y=center_y,
            radius=radius,
            coefficients=(A, B, C)
        )