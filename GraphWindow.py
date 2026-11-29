import csv
import os
import sys

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


def load_stylesheet(widget: QWidget):
    qss_path = os.path.join(os.path.dirname(__file__), "style.qss")
    if os.path.exists(qss_path):
        with open(qss_path, encoding="utf-8") as f:
            widget.setStyleSheet(f.read())


class GraphWindow(QWidget):
    """Secondary window for plotting temperature history and exporting to CSV."""

    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.setupUI()
        load_stylesheet(self)

    def setupUI(self):
        self.setWindowTitle("Graph Window - Heat Transfer")
        self.setMinimumSize(680, 440)

        self.main_layout = QHBoxLayout(self)
        self.main_layout.setContentsMargins(16, 16, 16, 16)
        self.main_layout.setSpacing(14)

        # Left Card: Matplotlib Canvas
        graph_card = QFrame()
        graph_card.setObjectName("card")
        graph_layout = QVBoxLayout(graph_card)
        graph_layout.setContentsMargins(12, 12, 12, 12)

        self.figure = Figure(layout="constrained", facecolor="#1e293b")
        self.ax = self.figure.add_subplot(111)
        self.style_axes()

        self.canvas = FigureCanvasQTAgg(self.figure)
        self.canvas.setMinimumSize(440, 360)
        graph_layout.addWidget(self.canvas)
        self.main_layout.addWidget(graph_card, 1)

        # Right Card: Controls
        controls_card = QFrame()
        controls_card.setObjectName("card")
        controls_layout = QVBoxLayout(controls_card)
        controls_layout.setContentsMargins(14, 14, 14, 14)
        controls_layout.setSpacing(10)

        title = QLabel("Plot Controls")
        title.setObjectName("card_title")
        controls_layout.addWidget(title)

        self.body_selector = QComboBox()
        self.body_selector.addItems(["Body 1", "Body 2", "Both Bodies"])
        self.body_selector.setMinimumWidth(150)
        controls_layout.addWidget(self.body_selector)

        self.draw_button = QPushButton("Draw")
        self.draw_button.setObjectName("primary_button")
        self.clear_button = QPushButton("Clear")
        self.export_button = QPushButton("Export to CSV")

        for button in (self.draw_button, self.clear_button, self.export_button):
            button.setMinimumWidth(150)
            controls_layout.addWidget(button)

        controls_layout.addStretch()
        self.main_layout.addWidget(controls_card)

        self.draw_button.clicked.connect(self.draw_graph)
        self.clear_button.clicked.connect(self.clear_graph)
        self.export_button.clicked.connect(self.export_to_csv)

    def style_axes(self):
        """Apply dark dashboard theme styling to Matplotlib axes."""
        self.ax.set_facecolor("#0f172a")
        self.ax.set_title("Temperature vs. Time", color="#f8fafc", fontsize=11, pad=10)
        self.ax.set_xlabel("Time (s)", color="#cbd5e1")
        self.ax.set_ylabel("Temperature (°C)", color="#cbd5e1")
        self.ax.tick_params(colors="#94a3b8")
        self.ax.spines["top"].set_visible(False)
        self.ax.spines["right"].set_visible(False)
        self.ax.spines["bottom"].set_color("#475569")
        self.ax.spines["left"].set_color("#475569")
        self.ax.grid(True, linestyle="--", alpha=0.25, color="#94a3b8")

    def draw_graph(self):
        if self.main_window is None or not self.main_window.time_history:
            QMessageBox.warning(
                self,
                "No Data",
                "Run the simulation first to collect temperature data.",
            )
            return

        selected = self.body_selector.currentText()
        t = self.main_window.time_history

        if selected in ("Body 1", "Both Bodies"):
            self.ax.plot(
                t,
                self.main_window.body1_temp_history,
                color="#f87171",
                linewidth=2.3,
                label="Body 1",
            )
        if selected in ("Body 2", "Both Bodies"):
            self.ax.plot(
                t,
                self.main_window.body2_temp_history,
                color="#38bdf8",
                linewidth=2.3,
                label="Body 2",
            )

        legend = self.ax.legend(facecolor="#1e293b", edgecolor="#475569")
        for text in legend.get_texts():
            text.set_color("#f8fafc")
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