Articulus – Interactive Circle Geometry Applications

Overview

This project implements two interactive computer graphics applications using Python and Tkinter.

Both applications share a reusable 20 × 20 point-grid model and coordinate mapping system.

Problem 1: Circle Rasterization

An interactive circle rasterization application that:

- Displays a 20 × 20 grid of equally spaced points.
- Captures the circle center using mouse interaction.
- Updates the circle preview while dragging.
- Identifies representative grid points using angular-sector selection.
- Highlights selected points in blue.
- Displays the original circle in thick blue.
- Displays inner and outer boundary circles in thin red.
- Supports drawing a new circle.

Problem 2: Best-Fit Circle

An interactive least-squares circle-fitting application that:

- Allows users to select and deselect grid points.
- Calculates a best-fit circle from selected points.
- Uses algebraic least-squares fitting.
- Constructs a 3 × 3 normal-equation system.
- Solves the system using Gaussian elimination with partial pivoting.
- Displays the fitted circle and calculated center.
- Handles insufficient and degenerate input points.
- Supports keyboard shortcuts.

Technology Stack

- Programming Language: Python
- GUI Framework: Tkinter
- Mathematical Computation: Python standard library
- Testing: unittest

Project Structure

Articulus_Python_Assignment/
│
├── common/
│   ├── __init__.py
│   ├── grid_model.py
│   └── coordinate_mapper.py
│
├── problem1_circle_rasterization/
│   ├── __init__.py
│   ├── circle_rasterizer.py
│   └── main.py
│
├── problem2_best_fit_circle/
│   ├── __init__.py
│   ├── circle_fitter.py
│   └── main.py
│
├── test_circle_fitter.py
├── requirements.txt
└── README.md

Installation

Prerequisites

- Python 3.10 or later
- Tkinter support

Step 1: Clone the repository

git clone YOUR_GITHUB_REPOSITORY_URL

Step 2: Navigate to the project

cd Articulus_Python_Assignment

Step 3: Create a virtual environment

python -m venv .venv

Activate it on Windows:

.venv\Scripts\activate

Step 4: Install dependencies

pip install -r requirements.txt

Running the Applications

Problem 1 – Circle Rasterization

python -m problem1_circle_rasterization.main

Problem 2 – Best-Fit Circle

python -m problem2_best_fit_circle.main

Keyboard Controls

Problem 1

- Mouse interaction: Draw a circle by selecting its center and dragging.
- Mouse release: Finalize the circle.

Problem 2

- Mouse click: Select or deselect a grid point.
- G: Generate the best-fit circle.
- C: Clear selected points and fitted circle.

Mathematical Approach

Circle Rasterization

The application identifies representative grid points using angular sectors and determines inner and outer radii from selected-point distances.

Best-Fit Circle

The circle equation is:

(x - a)² + (y - b)² = r²

Expanding:

x² + y² + Ax + By + C = 0

The implementation calculates the coefficients through algebraic least squares.

The normal equations are solved using Gaussian elimination with partial pivoting.

The center and radius are recovered using:

a = -A/2

b = -B/2

r = sqrt((A² + B²)/4 - C)

Testing

Run the automated tests:

python -m unittest discover -v

The circle-fitting test suite covers:

- Valid circle fitting.
- Insufficient points.
- Collinear points.
- Duplicate points.
- Nearly collinear points.
- Non-finite coordinates.
- Fitting with more than three points.

Dependencies

The implementation uses Python standard-library modules. No external numerical or GUI packages are required.

Author

Marreddy Gowtham Reddy

Project Purpose

Developed as a software engineering assessment demonstrating interactive graphics, coordinate mapping, geometric computation, numerical methods and Python application development.