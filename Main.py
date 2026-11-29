import sys
from body import Body
from AboutWindow import AboutWindow
from GraphWindow import GraphWindow
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QAbstractSpinBox,
    QApplication,
    QDoubleSpinBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QSlider,
    QVBoxLayout,
    QWidget,
)


class HeatTransfer(QWidget):
    """Main window for the Heat Transfer application."""

    def __init__(self):
        super().__init__()
        self.graph_window = None
        self.about_window = None

        self.body1 = None
        self.body2 = None

        self.dt = 0.05
        self.elapsed_time = 0.0
        self.time_history = []
        self.body1_temp_history = []
        self.body2_temp_history = []

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.timer_method)

        self.setupUI()

    def setupUI(self):
        """Build and arrange all widgets and layouts for the main window."""
        self.setWindowTitle("Heat Transfer")

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(20)

        def make_spinbox(minimum, maximum, decimals, value, suffix, readonly=False, step=1.0):
            spinbox = QDoubleSpinBox()
            spinbox.setRange(minimum, maximum)
            spinbox.setDecimals(decimals)
            spinbox.setSingleStep(step)
            spinbox.setValue(value)
            spinbox.setSuffix(suffix)
            spinbox.setMinimumWidth(110)
            if readonly:
                spinbox.setReadOnly(True)
                spinbox.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
                spinbox.setStyleSheet("background-color: lightgray; color: black;")
            return spinbox

        def make_body_frame(color):
            frame = QFrame()
            frame.setFixedSize(90, 180)
            frame.setStyleSheet(f"background-color: {color}; border-radius: 12px;")
            return frame

        def make_temp_slider(initial_value):
            slider = QSlider(Qt.Orientation.Vertical)
            slider.setRange(0, 200)
            slider.setValue(initial_value)
            slider.setFixedHeight(180)
            return slider

        # Top section: sliders, body frames, conductivity control, connecting bar
        top_layout = QHBoxLayout()
        top_layout.setSpacing(0)

        self.left_slider = make_temp_slider(200)
        top_layout.addWidget(self.left_slider)
        top_layout.addSpacing(12)

        self.left_body_frame = make_body_frame("rgb(255, 0, 0)")
        top_layout.addWidget(self.left_body_frame)

        center_top_layout = QVBoxLayout()
        center_top_layout.setContentsMargins(0, 0, 0, 0)
        center_top_layout.setSpacing(6)

        self.conductivity_label = QLabel("Conductivity")
        self.conductivity_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_top_layout.addWidget(self.conductivity_label)

        self.conductivity_spinbox = make_spinbox(0.01, 100.00, 2, 1.00, " J/s°C", step=0.1)
        center_top_layout.addWidget(
            self.conductivity_spinbox, alignment=Qt.AlignmentFlag.AlignHCenter
        )

        center_top_layout.addSpacing(16)

        self.connecting_bar = QFrame()
        self.connecting_bar.setFixedHeight(20)
        self.connecting_bar.setMinimumWidth(140)
        self.connecting_bar.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        self.connecting_bar.setStyleSheet("background-color: grey;")
        center_top_layout.addWidget(self.connecting_bar)
        center_top_layout.addStretch()

        top_layout.addLayout(center_top_layout, 1)

        self.right_body_frame = make_body_frame("rgb(0, 0, 0)")
        top_layout.addWidget(self.right_body_frame)
        top_layout.addSpacing(12)

        self.right_slider = make_temp_slider(0)
        top_layout.addWidget(self.right_slider)

        self.main_layout.addLayout(top_layout)

        # Bottom section: 3 columns (Body 1 inputs, control buttons, Body 2 inputs)
        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(20)

        # Left column (Body 1 inputs: label left, widget right)
        left_inputs_layout = QGridLayout()
        self.left_temp_label = QLabel("Temp.")
        self.left_temp_spinbox = make_spinbox(0.0, 200.0, 1, 200.0, " °C", readonly=True)
        self.left_mass_label = QLabel("Mass")
        self.left_mass_spinbox = make_spinbox(0.01, 1000.0, 2, 10.00, " kg")
        self.left_hcap_label = QLabel("H. Cap.")
        self.left_hcap_spinbox = make_spinbox(0.01, 100.0, 2, 0.40, " J/kg°C", step=0.1)

        left_rows = [
            (self.left_temp_label, self.left_temp_spinbox),
            (self.left_mass_label, self.left_mass_spinbox),
            (self.left_hcap_label, self.left_hcap_spinbox),
        ]
        for row, (label, spinbox) in enumerate(left_rows):
            left_inputs_layout.addWidget(label, row, 0)
            left_inputs_layout.addWidget(spinbox, row, 1)

        # Center column (action buttons stacked vertically)
        center_buttons_layout = QVBoxLayout()
        center_buttons_layout.setSpacing(8)

        self.start_button = QPushButton("Start")
        self.start_button.setCheckable(True)
        self.start_button.setStyleSheet(
            "color: green; font-size: 14pt; font-weight: bold;"
        )
        self.start_button.setMinimumWidth(100)

        self.graphs_button = QPushButton("Graphs")
        self.graphs_button.setMinimumWidth(100)
        self.graphs_button.clicked.connect(self.open_graph_window)

        self.about_button = QPushButton("About")
        self.about_button.setMinimumWidth(100)
        self.about_button.clicked.connect(self.open_about_window)

        center_buttons_layout.addWidget(self.start_button)
        center_buttons_layout.addWidget(self.graphs_button)
        center_buttons_layout.addWidget(self.about_button)

        # Right column (Body 2 inputs: widget left, label right)
        right_inputs_layout = QGridLayout()
        self.right_temp_spinbox = make_spinbox(0.0, 200.0, 1, 0.0, " °C", readonly=True)
        self.right_temp_label = QLabel("Temp.")
        self.right_mass_spinbox = make_spinbox(0.01, 1000.0, 2, 10.00, " kg")
        self.right_mass_label = QLabel("Mass")
        self.right_hcap_spinbox = make_spinbox(0.01, 100.0, 2, 0.40, " J/kg°C", step=0.1)
        self.right_hcap_label = QLabel("H. Cap.")

        right_rows = [
            (self.right_temp_spinbox, self.right_temp_label),
            (self.right_mass_spinbox, self.right_mass_label),
            (self.right_hcap_spinbox, self.right_hcap_label),
        ]
        for row, (spinbox, label) in enumerate(right_rows):
            right_inputs_layout.addWidget(spinbox, row, 0)
            right_inputs_layout.addWidget(label, row, 1)

        bottom_layout.addLayout(left_inputs_layout)
        bottom_layout.addLayout(center_buttons_layout)
        bottom_layout.addLayout(right_inputs_layout)

        self.main_layout.addLayout(bottom_layout)

        # Signal connections for sliders and Start/Stop button
        self.left_slider.valueChanged.connect(self.left_temperature_changed)
        self.right_slider.valueChanged.connect(self.right_temperature_changed)
        self.start_button.toggled.connect(self.start_stop_button_method)

    def update_body_color(self, frame: QFrame, temperature: float):
        red = int(max(0, min(255, round((temperature / 200.0) * 255))))
        frame.setStyleSheet(f"background-color: rgb({red}, 0, 0); border-radius: 12px;")

    def left_temperature_changed(self, value: int):
        self.left_temp_spinbox.setValue(value)
        self.update_body_color(self.left_body_frame, value)

    def right_temperature_changed(self, value: int):
        self.right_temp_spinbox.setValue(value)
        self.update_body_color(self.right_body_frame, value)

    def start_stop_button_method(self, checked: bool):
        if checked:
            self.start_button.setText("Stop")
            self.start_button.setStyleSheet(
                "color: red; font-size: 14pt; font-weight: bold;"
            )

            self.body1 = Body(
                self.left_mass_spinbox.value(),
                self.left_hcap_spinbox.value(),
                self.left_temp_spinbox.value(),
            )
            self.body2 = Body(
                self.right_mass_spinbox.value(),
                self.right_hcap_spinbox.value(),
                self.right_temp_spinbox.value(),
            )

            self.elapsed_time = 0.0
            self.time_history = [0.0]
            self.body1_temp_history = [self.body1.temperature]
            self.body2_temp_history = [self.body2.temperature]

            self.timer.start(int(self.dt * 1000))
        else:
            self.timer.stop()
            self.start_button.setText("Start")
            self.start_button.setStyleSheet(
                "color: green; font-size: 14pt; font-weight: bold;"
            )

    def timer_method(self):
        sigma = self.conductivity_spinbox.value()
        t1 = self.body1.temperature
        t2 = self.body2.temperature

        i1 = sigma * (t2 - t1)
        i2 = sigma * (t1 - t2)
        delta_q1 = i1 * self.dt
        delta_q2 = i2 * self.dt

        new_t1 = self.body1.add_heat(delta_q1)
        new_t2 = self.body2.add_heat(delta_q2)

        self.elapsed_time += self.dt
        self.time_history.append(self.elapsed_time)
        self.body1_temp_history.append(new_t1)
        self.body2_temp_history.append(new_t2)

        # Update sliders first, then exact temperature displays and colors
        self.left_slider.setValue(int(max(0, min(200, round(new_t1)))))
        self.right_slider.setValue(int(max(0, min(200, round(new_t2)))))
        self.left_temp_spinbox.setValue(new_t1)
        self.right_temp_spinbox.setValue(new_t2)
        self.update_body_color(self.left_body_frame, new_t1)
        self.update_body_color(self.right_body_frame, new_t2)

    def open_graph_window(self):
        if self.graph_window is None:
            self.graph_window = GraphWindow(self)
        self.graph_window.show()
        self.graph_window.raise_()
        self.graph_window.activateWindow()

    def open_about_window(self):
        if self.about_window is None:
            self.about_window = AboutWindow()
        self.about_window.show()
        self.about_window.raise_()
        self.about_window.activateWindow()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = HeatTransfer()
    window.show()
    sys.exit(app.exec())