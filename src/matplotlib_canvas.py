# src/matplotlib_canvas.py
# This file provides a widget to embed Matplotlib plots into a PyQt application.

import matplotlib
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PyQt6.QtWidgets import QWidget, QVBoxLayout

# Ensure Matplotlib uses the 'Agg' backend for compatibility with PyQt
matplotlib.use('Agg')

class MatplotlibCanvas(QWidget):
    """
    A custom QWidget that embeds a Matplotlib Figure.
    This allows Matplotlib charts to be displayed within the PyQt user interface.
    """
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        super().__init__(parent)

        # Create a Matplotlib Figure object, which will contain the plot
        self.figure = Figure(figsize=(width, height), dpi=dpi)

        # Create a canvas widget to render the figure
        self.canvas = FigureCanvas(self.figure)

        # The 'axes' is the actual plotting area on the figure
        self.axes = self.figure.add_subplot(111)

        # Set up the layout to hold the canvas
        layout = QVBoxLayout()
        layout.addWidget(self.canvas)
        self.setLayout(layout)

    def draw(self):
        """
        Redraws the canvas. This should be called after making changes to the plot.
        """
        self.canvas.draw()