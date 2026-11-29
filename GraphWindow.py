import sys

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QHBoxLayout,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class GraphWindow(QWidget):
    """Visual skeleton for the secondary Graph Window."""

    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.setupUI()

    def setupUI(self):
        """Build and arrange the Matplotlib canvas and control panel."""
        self.setWindowTitle("Graph Window")

        self.main_layout = QHBoxLayout(self)
        self.main_layout.setContentsMargins(15, 15, 15, 15)
        self.main_layout.setSpacing(15)

        # Left side: Matplotlib graph area
        self.figure = Figure(layout="constrained")
        self.ax = self.figure.add_subplot(111)
        self.ax.set_xlabel("Time (s)")
        self.ax.set_ylabel("Temperature (°C)")
        self.ax.spines["top"].set_visible(False)
        self.ax.spines["right"].set_visible(False)

        self.canvas = FigureCanvasQTAgg(self.figure)
        self.canvas.setMinimumSize(400, 350)
        self.main_layout.addWidget(self.canvas, 1)

        # Right side: controls stacked vertically, aligned to the top
        controls_layout = QVBoxLayout()
        controls_layout.setSpacing(10)

        self.body_selector = QComboBox()
        self.body_selector.addItems(["Body 1", "Body 2"])
        self.body_selector.setMinimumWidth(140)
        self.body_selector.setMinimumHeight(30)
        controls_layout.addWidget(self.body_selector)

        self.draw_button = QPushButton("Draw")
        self.clear_button = QPushButton("Clear")
        self.export_button = QPushButton("Export to CSV")

        for button in (self.draw_button, self.clear_button, self.export_button):
            button.setMinimumWidth(140)
            button.setMinimumHeight(32)
            controls_layout.addWidget(button)

        controls_layout.addStretch()
        self.main_layout.addLayout(controls_layout)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = GraphWindow()
    window.show()
    sys.exit(app.exec())
