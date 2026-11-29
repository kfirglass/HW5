import os
import sys
from AboutWindow import AboutWindow
from body import Body
from GraphWindow import GraphWindow
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QAbstractSpinBox,
    QApplication,
    QCheckBox,
    QComboBox,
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


MATERIALS = {
    "Custom": None,
    "Gold (0.13)": 0.13,
    "Copper (0.39)": 0.39,
    "Iron / Steel (0.45)": 0.45,
    "Glass (0.84)": 0.84,
    "Aluminum (0.90)": 0.90,
    "Water (4.18)": 4.18,
}


def load_stylesheet(widget: QWidget):
    qss_path = os.path.join(os.path.dirname(__file__), "style.qss")
    if os.path.exists(qss_path):
        with open(qss_path, encoding="utf-8") as f:
            widget.setStyleSheet(f.read())


class HeatTransfer(QWidget):
    """Main window for the Heat Transfer simulation with bonus features."""

    def __init__(self):
        super().__init__()
        self.graph_window = None
        self.about_window = None

        self.body1 = None
        self.body2 = None

        self.dt = 0.05  # Time step in seconds (50 ms)
        self.elapsed_time = 0.0
        self.time_history = []
        self.body1_temp_history = []
        self.body2_temp_history = []

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.timer_method)

        self.setupUI()
        load_stylesheet(self)
        self.update_visuals(
            self.left_temp_spinbox.value(), self.right_temp_spinbox.value()
        )

    def setupUI(self):
        """Build the modern dashboard UI and connect all signals."""
        self.setWindowTitle("Heat Transfer Simulator")
        self.setMinimumWidth(780)

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(18, 18, 18, 18)
        self.main_layout.setSpacing(14)

        def make_spinbox(
            minimum, maximum, decimals, value, suffix, readonly=False, step=1.0
        ):
            spinbox = QDoubleSpinBox()
            spinbox.setRange(minimum, maximum)
            spinbox.setDecimals(decimals)
            spinbox.setSingleStep(step)
            spinbox.setValue(value)
            spinbox.setSuffix(suffix)
            spinbox.setMinimumWidth(125)
            if readonly:
                spinbox.setReadOnly(True)
                spinbox.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
            return spinbox

        def make_label(text):
            lbl = QLabel(text)
            lbl.setObjectName("field_label")
            return lbl

        def make_temp_slider(initial_value):
            slider = QSlider(Qt.Orientation.Vertical)
            slider.setRange(0, 200)
            slider.setValue(initial_value)
            slider.setFixedHeight(190)
            return slider

        # --- Top Header / Status Bar ---
        header_frame = QFrame()
        header_frame.setObjectName("status_bar")
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(16, 10, 16, 10)

        title_label = QLabel("Heat Conduction Lab")
        title_label.setObjectName("app_title")

        self.time_status_label = QLabel("Time: 0.00 s")
        self.time_status_label.setObjectName("status_pill")

        self.state_status_label = QLabel("Ready")
        self.state_status_label.setObjectName("status_pill")

        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(self.time_status_label)
        header_layout.addSpacing(8)
        header_layout.addWidget(self.state_status_label)
        self.main_layout.addWidget(header_frame)

        # --- Visual Simulation Stage (Card) ---
        stage_card = QFrame()
        stage_card.setObjectName("card")
        stage_layout = QHBoxLayout(stage_card)
        stage_layout.setContentsMargins(22, 20, 22, 20)
        stage_layout.setSpacing(0)

        # Left Slider & Body 1
        self.left_slider = make_temp_slider(200)
        stage_layout.addWidget(self.left_slider)
        stage_layout.addSpacing(14)

        left_body_col = QVBoxLayout()
        left_body_col.setSpacing(6)
        self.left_body_frame = QFrame()
        self.left_body_frame.setFixedSize(110, 190)
        left_body_col.addWidget(self.left_body_frame, alignment=Qt.AlignmentFlag.AlignCenter)

        self.left_heater_badge = QLabel("Heater: OFF")
        self.left_heater_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.left_heater_badge.setStyleSheet(
            "font-size: 8.5pt; color: #64748b; background-color: transparent;"
        )
        left_body_col.addWidget(self.left_heater_badge)
        stage_layout.addLayout(left_body_col)

        # Center Conductivity & Live Gradient Bridge
        center_bridge_layout = QVBoxLayout()
        center_bridge_layout.setContentsMargins(0, 0, 0, 0)
        center_bridge_layout.setSpacing(8)

        center_bridge_layout.addStretch()

        self.conductivity_label = make_label("Conductivity (σ)")
        self.conductivity_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_bridge_layout.addWidget(self.conductivity_label)

        self.conductivity_spinbox = make_spinbox(
            0.01, 100.00, 2, 1.00, " J/s°C", step=0.1
        )
        center_bridge_layout.addWidget(
            self.conductivity_spinbox, alignment=Qt.AlignmentFlag.AlignHCenter
        )

        self.connecting_bar = QFrame()
        self.connecting_bar.setFixedHeight(26)
        self.connecting_bar.setMinimumWidth(180)
        self.connecting_bar.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        center_bridge_layout.addWidget(self.connecting_bar)

        self.flux_label = QLabel("→ 200.0 W")
        self.flux_label.setObjectName("flux_label")
        self.flux_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_bridge_layout.addWidget(
            self.flux_label, alignment=Qt.AlignmentFlag.AlignHCenter
        )

        center_bridge_layout.addStretch()
        stage_layout.addLayout(center_bridge_layout, 1)

        # Right Body 2 & Right Slider
        right_body_col = QVBoxLayout()
        right_body_col.setSpacing(6)
        self.right_body_frame = QFrame()
        self.right_body_frame.setFixedSize(110, 190)
        right_body_col.addWidget(self.right_body_frame, alignment=Qt.AlignmentFlag.AlignCenter)

        self.right_heater_badge = QLabel("Heater: OFF")
        self.right_heater_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.right_heater_badge.setStyleSheet(
            "font-size: 8.5pt; color: #64748b; background-color: transparent;"
        )
        right_body_col.addWidget(self.right_heater_badge)
        stage_layout.addLayout(right_body_col)

        stage_layout.addSpacing(14)
        self.right_slider = make_temp_slider(0)
        stage_layout.addWidget(self.right_slider)

        self.main_layout.addWidget(stage_card)

        # --- Bottom Section: 3 Styled Cards ---
        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(14)

        # Body 1 Parameters Card
        left_card = QFrame()
        left_card.setObjectName("card")
        left_card_layout = QVBoxLayout(left_card)
        left_card_layout.setContentsMargins(16, 14, 16, 14)
        left_card_layout.setSpacing(10)

        left_title = QLabel("Body 1")
        left_title.setObjectName("card_title")
        left_card_layout.addWidget(left_title)

        left_grid = QGridLayout()
        left_grid.setSpacing(8)
        self.left_material_combo = QComboBox()
        self.left_material_combo.addItems(list(MATERIALS.keys()))
        self.left_temp_spinbox = make_spinbox(0.0, 999.9, 1, 200.0, " °C", readonly=True)
        self.left_mass_spinbox = make_spinbox(0.01, 1000.0, 2, 10.00, " kg")
        self.left_hcap_spinbox = make_spinbox(0.01, 100.0, 2, 0.40, " J/kg°C", step=0.1)
        self.left_heater_spinbox = make_spinbox(0.0, 500.0, 1, 0.0, " W", step=5.0)

        left_rows = [
            ("Material", self.left_material_combo),
            ("Temp.", self.left_temp_spinbox),
            ("Mass", self.left_mass_spinbox),
            ("H. Cap.", self.left_hcap_spinbox),
            ("Heater", self.left_heater_spinbox),
        ]
        for row, (text, widget) in enumerate(left_rows):
            left_grid.addWidget(make_label(text), row, 0)
            left_grid.addWidget(widget, row, 1)
        left_card_layout.addLayout(left_grid)

        # Center Controls Card
        center_card = QFrame()
        center_card.setObjectName("card")
        center_card_layout = QVBoxLayout(center_card)
        center_card_layout.setContentsMargins(16, 14, 16, 14)
        center_card_layout.setSpacing(10)

        controls_title = QLabel("Controls")
        controls_title.setObjectName("card_title")
        controls_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_card_layout.addWidget(controls_title)

        self.start_button = QPushButton("Start")
        self.start_button.setObjectName("start_button")
        self.start_button.setCheckable(True)

        self.reset_button = QPushButton("Reset")
        self.graphs_button = QPushButton("Graphs")
        self.graphs_button.setObjectName("primary_button")
        self.about_button = QPushButton("About")

        self.auto_stop_checkbox = QCheckBox("Auto-stop at\nequilibrium")
        self.auto_stop_checkbox.setChecked(True)

        center_card_layout.addWidget(self.start_button)
        center_card_layout.addWidget(self.reset_button)
        center_card_layout.addWidget(self.graphs_button)
        center_card_layout.addWidget(self.about_button)
        center_card_layout.addStretch()
        center_card_layout.addWidget(self.auto_stop_checkbox)

        # Body 2 Parameters Card
        right_card = QFrame()
        right_card.setObjectName("card")
        right_card_layout = QVBoxLayout(right_card)
        right_card_layout.setContentsMargins(16, 14, 16, 14)
        right_card_layout.setSpacing(10)

        right_title = QLabel("Body 2")
        right_title.setObjectName("card_title")
        right_title.setAlignment(Qt.AlignmentFlag.AlignRight)
        right_card_layout.addWidget(right_title)

        right_grid = QGridLayout()
        right_grid.setSpacing(8)
        self.right_material_combo = QComboBox()
        self.right_material_combo.addItems(list(MATERIALS.keys()))
        self.right_temp_spinbox = make_spinbox(0.0, 999.9, 1, 0.0, " °C", readonly=True)
        self.right_mass_spinbox = make_spinbox(0.01, 1000.0, 2, 10.00, " kg")
        self.right_hcap_spinbox = make_spinbox(0.01, 100.0, 2, 0.40, " J/kg°C", step=0.1)
        self.right_heater_spinbox = make_spinbox(0.0, 500.0, 1, 0.0, " W", step=5.0)

        right_rows = [
            (self.right_material_combo, "Material"),
            (self.right_temp_spinbox, "Temp."),
            (self.right_mass_spinbox, "Mass"),
            (self.right_hcap_spinbox, "H. Cap."),
            (self.right_heater_spinbox, "Heater"),
        ]
        for row, (widget, text) in enumerate(right_rows):
            right_grid.addWidget(widget, row, 0)
            right_grid.addWidget(make_label(text), row, 1)
        right_card_layout.addLayout(right_grid)

        bottom_layout.addWidget(left_card, 1)
        bottom_layout.addWidget(center_card)
        bottom_layout.addWidget(right_card, 1)
        self.main_layout.addLayout(bottom_layout)

        # --- Signal Connections ---
        self.left_slider.valueChanged.connect(self.left_temperature_changed)
        self.right_slider.valueChanged.connect(self.right_temperature_changed)
        self.left_slider.sliderMoved.connect(self.left_slider_user_moved)
        self.right_slider.sliderMoved.connect(self.right_slider_user_moved)

        self.left_material_combo.currentTextChanged.connect(self.left_material_changed)
        self.right_material_combo.currentTextChanged.connect(self.right_material_changed)
        self.left_hcap_spinbox.valueChanged.connect(
            lambda: self.mark_custom_material(self.left_material_combo)
        )
        self.right_hcap_spinbox.valueChanged.connect(
            lambda: self.mark_custom_material(self.right_material_combo)
        )

        self.left_heater_spinbox.valueChanged.connect(self.update_heater_badges)
        self.right_heater_spinbox.valueChanged.connect(self.update_heater_badges)
        self.conductivity_spinbox.valueChanged.connect(lambda: self.refresh_flux_display())

        self.start_button.toggled.connect(self.start_stop_button_method)
        self.reset_button.clicked.connect(self.reset_simulation)
        self.graphs_button.clicked.connect(self.open_graph_window)
        self.about_button.clicked.connect(self.open_about_window)

    @staticmethod
    def temp_to_red(temperature: float) -> int:
        """Map temperature [0, 200] across the full red RGB range [0, 255]."""
        return int(max(0, min(255, round((temperature / 200.0) * 255))))

    def update_visuals(self, t1: float, t2: float):
        """Update body colors, live thermal bridge gradient, and heat flux badge."""
        r1 = self.temp_to_red(t1)
        r2 = self.temp_to_red(t2)

        border1 = "#f59e0b" if self.left_heater_spinbox.value() > 0 else "#475569"
        border2 = "#f59e0b" if self.right_heater_spinbox.value() > 0 else "#475569"

        self.left_body_frame.setStyleSheet(
            f"background-color: rgb({r1}, 0, 0);"
            f"border: 2px solid {border1};"
            f"border-radius: 14px;"
        )
        self.right_body_frame.setStyleSheet(
            f"background-color: rgb({r2}, 0, 0);"
            f"border: 2px solid {border2};"
            f"border-radius: 14px;"
        )
        self.connecting_bar.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:0, "
            f"stop:0 rgb({r1}, 0, 0), stop:1 rgb({r2}, 0, 0));"
            f"border-top: 1px solid #475569;"
            f"border-bottom: 1px solid #475569;"
        )
        self.refresh_flux_display(t1, t2)

    def refresh_flux_display(self, t1=None, t2=None):
        if t1 is None:
            t1 = self.left_temp_spinbox.value()
        if t2 is None:
            t2 = self.right_temp_spinbox.value()

        sigma = self.conductivity_spinbox.value()
        heat_flow = sigma * (t1 - t2)  # Positive = left -> right
        if abs(heat_flow) < 0.05:
            self.flux_label.setText("Equilibrium (0.0 W)")
        elif heat_flow > 0:
            self.flux_label.setText(f"Heat Flow: → {abs(heat_flow):.1f} W")
        else:
            self.flux_label.setText(f"Heat Flow: ← {abs(heat_flow):.1f} W")

    def update_heater_badges(self):
        p1 = self.left_heater_spinbox.value()
        p2 = self.right_heater_spinbox.value()

        if p1 > 0:
            self.left_heater_badge.setText(f"Heater ON: {p1:.1f} W")
            self.left_heater_badge.setStyleSheet(
                "font-size: 8.5pt; font-weight: bold; color: #fbbf24; background-color: transparent;"
            )
        else:
            self.left_heater_badge.setText("Heater: OFF")
            self.left_heater_badge.setStyleSheet(
                "font-size: 8.5pt; color: #64748b; background-color: transparent;"
            )

        if p2 > 0:
            self.right_heater_badge.setText(f"Heater ON: {p2:.1f} W")
            self.right_heater_badge.setStyleSheet(
                "font-size: 8.5pt; font-weight: bold; color: #fbbf24; background-color: transparent;"
            )
        else:
            self.right_heater_badge.setText("Heater: OFF")
            self.right_heater_badge.setStyleSheet(
                "font-size: 8.5pt; color: #64748b; background-color: transparent;"
            )

        self.update_visuals(
            self.left_temp_spinbox.value(), self.right_temp_spinbox.value()
        )

    def left_material_changed(self, material_name: str):
        value = MATERIALS.get(material_name)
        if value is not None:
            self.left_hcap_spinbox.blockSignals(True)
            self.left_hcap_spinbox.setValue(value)
            self.left_hcap_spinbox.blockSignals(False)

    def right_material_changed(self, material_name: str):
        value = MATERIALS.get(material_name)
        if value is not None:
            self.right_hcap_spinbox.blockSignals(True)
            self.right_hcap_spinbox.setValue(value)
            self.right_hcap_spinbox.blockSignals(False)

    @staticmethod
    def mark_custom_material(combo: QComboBox):
        combo.blockSignals(True)
        combo.setCurrentText("Custom")
        combo.blockSignals(False)

    def left_temperature_changed(self, value: int):
        self.left_temp_spinbox.setValue(value)
        self.update_visuals(value, self.right_temp_spinbox.value())

    def right_temperature_changed(self, value: int):
        self.right_temp_spinbox.setValue(value)
        self.update_visuals(self.left_temp_spinbox.value(), value)

    def left_slider_user_moved(self, value: int):
        if self.timer.isActive() and self.body1 is not None:
            self.body1.temperature = float(value)

    def right_slider_user_moved(self, value: int):
        if self.timer.isActive() and self.body2 is not None:
            self.body2.temperature = float(value)

    def set_static_inputs_enabled(self, enabled: bool):
        for widget in (
            self.left_material_combo,
            self.left_mass_spinbox,
            self.left_hcap_spinbox,
            self.right_material_combo,
            self.right_mass_spinbox,
            self.right_hcap_spinbox,
        ):
            widget.setEnabled(enabled)

    def start_stop_button_method(self, checked: bool):
        if checked:
            self.start_button.setText("Stop")
            self.state_status_label.setText("Running")
            self.state_status_label.setStyleSheet("color: #4ade80;")
            self.set_static_inputs_enabled(False)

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
            self.time_status_label.setText("Time: 0.00 s")

            self.timer.start(int(self.dt * 1000))
        else:
            self.timer.stop()
            self.start_button.setText("Start")
            self.state_status_label.setText("Paused")
            self.state_status_label.setStyleSheet("color: #38bdf8;")
            self.set_static_inputs_enabled(True)

    def reset_simulation(self):
        if self.start_button.isChecked():
            self.start_button.setChecked(False)

        self.elapsed_time = 0.0
        self.time_history = []
        self.body1_temp_history = []
        self.body2_temp_history = []

        self.left_slider.setValue(200)
        self.right_slider.setValue(0)
        self.left_temp_spinbox.setValue(200.0)
        self.right_temp_spinbox.setValue(0.0)
        self.left_heater_spinbox.setValue(0.0)
        self.right_heater_spinbox.setValue(0.0)
        self.conductivity_spinbox.setValue(1.00)
        self.time_status_label.setText("Time: 0.00 s")
        self.state_status_label.setText("Ready")
        self.state_status_label.setStyleSheet("color: #38bdf8;")
        self.update_visuals(200.0, 0.0)

    def timer_method(self):
        sigma = self.conductivity_spinbox.value()
        p1 = self.left_heater_spinbox.value()
        p2 = self.right_heater_spinbox.value()

        t1 = self.body1.temperature
        t2 = self.body2.temperature

        # Heat conduction + external heaters (Watts = J/s)
        i1 = sigma * (t2 - t1)
        i2 = sigma * (t1 - t2)
        delta_q1 = (i1 + p1) * self.dt
        delta_q2 = (i2 + p2) * self.dt

        new_t1 = self.body1.add_heat(delta_q1)
        new_t2 = self.body2.add_heat(delta_q2)

        self.elapsed_time += self.dt
        self.time_history.append(self.elapsed_time)
        self.body1_temp_history.append(new_t1)
        self.body2_temp_history.append(new_t2)
        self.time_status_label.setText(f"Time: {self.elapsed_time:.2f} s")

        # Update sliders first, then exact temperatures and visuals
        self.left_slider.setValue(int(max(0, min(200, round(new_t1)))))
        self.right_slider.setValue(int(max(0, min(200, round(new_t2)))))
        self.left_temp_spinbox.setValue(new_t1)
        self.right_temp_spinbox.setValue(new_t2)
        self.update_visuals(new_t1, new_t2)

        # Auto-stop at thermal equilibrium (when heaters are off)
        if (
            self.auto_stop_checkbox.isChecked()
            and p1 == 0.0
            and p2 == 0.0
            and abs(new_t1 - new_t2) < 0.1
        ):
            self.start_button.setChecked(False)
            self.state_status_label.setText("Equilibrium Reached")
            self.state_status_label.setStyleSheet("color: #fbbf24;")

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