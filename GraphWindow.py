import csv
import os
import sys

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class GraphWindow(QWidget):
    """Secondary window for plotting temperature history and exporting to CSV."""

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
        self.style_axes()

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

        # Connect buttons to methods
        self.draw_button.clicked.connect(self.draw_graph)
        self.clear_button.clicked.connect(self.clear_graph)
        self.export_button.clicked.connect(self.export_to_csv)

    def style_axes(self):
        """Style the Matplotlib axes consistently."""
        self.ax.set_xlabel("Time (s)")
        self.ax.set_ylabel("Temperature (°C)")
        self.ax.spines["top"].set_visible(False)
        self.ax.spines["right"].set_visible(False)
        self.ax.grid(True, linestyle="--", alpha=0.4)

    def draw_graph(self):
        if self.main_window is None or not self.main_window.time_history:
            QMessageBox.warning(
                self,
                "No Data",
                "Run the simulation first to collect temperature data.",
            )
            return

        selected_body = self.body_selector.currentText()
        time_data = self.main_window.time_history

        if selected_body == "Body 1":
            self.ax.plot(
                time_data,
                self.main_window.body1_temp_history,
                color="red",
                linewidth=2,
                label="Body 1",
            )
        else:
            self.ax.plot(
                time_data,
                self.main_window.body2_temp_history,
                color="blue",
                linewidth=2,
                label="Body 2",
            )

        self.ax.legend()
        self.canvas.draw()

    def clear_graph(self):
        self.ax.clear()
        self.style_axes()
        self.canvas.draw()

    def export_to_csv(self):
        if self.main_window is None or not self.main_window.time_history:
            QMessageBox.warning(
                self,
                "No Data",
                "Run the simulation first before exporting to CSV.",
            )
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Export Simulation Data",
            "heat_transfer_data.csv",
            "CSV Files (*.csv)",
        )
        if not file_path:
            return

        with open(file_path, mode="w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["Time (s)", "Body 1 Temp (°C)", "Body 2 Temp (°C)"])
            for t, t1, t2 in zip(
                self.main_window.time_history,
                self.main_window.body1_temp_history,
                self.main_window.body2_temp_history,
            ):
                writer.writerow([round(t, 3), round(t1, 3), round(t2, 3)])

        os.startfile(file_path)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = GraphWindow()
    window.show()
    sys.exit(app.exec())