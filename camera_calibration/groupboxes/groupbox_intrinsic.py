import logging
from pathlib import Path

import numpy as np
import qtawesome as qta
from camera_calibration.custom_components import PathEdit
from camera_calibration.defs import QtCore, QtWidgets, Signal
from camera_calibration.funcs import (
    get_undistort_funcs,
    load_intrinsic,
)


class LoadIntrinsicGroupbox(QtWidgets.QGroupBox):
    intrinsic_settings_updated = Signal(bool, object, object)

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        self.setTitle("Load Settings")

        self.cal_ok = False
        self.K = None
        self.D = None
        self.fisheye = None
        self.map_x, self.map_y, self.new_K = None, None, None
        self.frame_shape = None
        self.mutex = QtCore.QMutex()

        grid = QtWidgets.QGridLayout(self)

        self.icon_size = 18
        self.cal_status_label = QtWidgets.QLabel(self)
        self.cross_icon = qta.icon("mdi.close-circle", color="red")
        self.tick_icon = qta.icon("mdi.check-circle", color="green")
        self.cal_status_label.setPixmap(self.cross_icon.pixmap(self.icon_size))
        self.cal_status_label.setToolTip("Calibration unsuccessful.")
        grid.addWidget(self.cal_status_label, 0, 0)

        self.intrinsic_cal_file_edit = PathEdit("file", self)
        self.intrinsic_cal_file_edit.acceptDrops()
        self.intrinsic_cal_file_edit.setSizePolicy(
            QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Preferred
        )
        self.intrinsic_cal_file_edit.textChanged.connect(self.update_intrinsic_cal)
        self.intrinsic_cal_file_edit.setToolTip("Calibration file path.")
        grid.addWidget(self.intrinsic_cal_file_edit, 0, 1)

        self.dir_button = QtWidgets.QPushButton(self)
        self.dir_button.setText("…")
        self.dir_button.setFlat(True)
        self.dir_button.setMaximumWidth(20)
        self.dir_button.setFocusPolicy(QtCore.Qt.NoFocus)
        self.dir_button.clicked.connect(self.set_dir)
        self.dir_button.setToolTip("Get calibration file.")
        grid.addWidget(self.dir_button, 0, 2)

        self.scale_spinbox = QtWidgets.QDoubleSpinBox(self)
        self.scale_spinbox.setRange(0.1, 2.0)
        self.scale_spinbox.setDecimals(1)
        self.scale_spinbox.setSingleStep(0.1)
        self.scale_spinbox.setValue(1)
        self.scale_spinbox.valueChanged.connect(self.update_intrinsic_cal)
        grid.addWidget(self.scale_spinbox, 1, 1)

    def set_dir(self, path: Path = None):
        if path is None:
            file_name, _ = QtWidgets.QFileDialog.getOpenFileName(self)
        else:
            file_name = str(path.resolve())
        if file_name:
            self.intrinsic_cal_file_edit.blockSignals(True)
            self.intrinsic_cal_file_edit.setText(file_name)
            self.intrinsic_cal_file_edit.blockSignals(False)
            self.update_intrinsic_cal()

    def set_cal_ok(self):
        self.cal_ok = True
        self.cal_status_label.setPixmap(self.tick_icon.pixmap(self.icon_size))
        self.cal_status_label.setToolTip("Calibration successful.")

    def set_cal_bad(self):
        self.cal_ok = False
        self.cal_status_label.setPixmap(self.cross_icon.pixmap(self.icon_size))
        self.cal_status_label.setToolTip("Calibration unsuccessful.")

        self.K = None
        self.D = None
        self.fisheye = None

        self.map_x, self.map_y, self.new_K = None, None, None

    def set_frame_shape(self, shape):
        self.frame_shape = shape
        self.update_intrinsic_cal()

    @property
    def scale(self):
        return self.scale_spinbox.value()

    def update_intrinsic_cal(self):
        self.mutex.lock()
        try:
            file_name = self.intrinsic_cal_file_edit.text()
            self.K, self.D, self.fisheye = load_intrinsic(Path(file_name).resolve())
            self.set_cal_ok()
            if self.frame_shape is not None:
                self.map_x, self.map_y, self.new_K = get_undistort_funcs(
                    self.frame_shape, self.K, self.D, self.fisheye, self.scale
                )
            logging.info(f"Intrinsic calibration load successful. File: {file_name}")
            logging_repr = (
                lambda x: np.array_repr(x).replace(" ", "").replace("\n", " ")
            )
            logging.info(f"K: {logging_repr(self.K)}")
            logging.info(f"D: {logging_repr(self.D)}")
            logging.info(f"fisheye: {self.fisheye}")
            if self.frame_shape is not None:
                logging.info(f"new_K: {logging_repr(self.new_K)}")

        except Exception as e:
            self.set_cal_bad()
            logging.warning(f"Intrinsic calibration load unsuccessful. {e}")
        self.mutex.unlock()

        if self.frame_shape and self.cal_ok:
            self.intrinsic_settings_updated.emit(self.cal_ok, self.map_x, self.map_y)
        else:
            self.intrinsic_settings_updated.emit(False, None, None)


if __name__ == "__main__":
    app = QtWidgets.QApplication([])
    widget = LoadIntrinsicGroupbox()
    widget.show()

    app.exec()
