import re

import qtawesome as qta

from camera_calibration.defs import QtCore, QtWidgets
from camera_calibration.funcs.opencv_camera import get_cameras


class SelectCameraDialog(QtWidgets.QDialog):
    def __init__(self, camera_no=0, parent=None):
        super().__init__(parent=parent)

        self.setWindowFlags(QtCore.Qt.WindowType.Window)
        self.setWindowFlag(QtCore.Qt.WindowContextHelpButtonHint, False)
        self.setWindowTitle("Select Camera")
        self.setWindowIcon(qta.icon("mdi6.magnify-scan"))

        self.resize(300, 10)
        self.main_layout = QtWidgets.QVBoxLayout(self)

        self.cameras = []
        self.camera_no = camera_no

        devices_layout = QtWidgets.QHBoxLayout()
        self.main_layout.addLayout(devices_layout)

        self.devices_combobox = QtWidgets.QComboBox(self)
        self.devices_combobox.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Maximum
        )
        devices_layout.addWidget(self.devices_combobox)

        self.form_layout = QtWidgets.QFormLayout()
        self.main_layout.addLayout(self.form_layout)

        self.main_layout.addStretch()

        self.ok_button = QtWidgets.QPushButton("OK")
        self.ok_button.clicked.connect(self.completed)
        self.main_layout.addWidget(self.ok_button)

        self.main_layout.addStretch()

        self.cameras = get_cameras(10)
        self.devices_combobox.addItems([f"Camera {i}" for i in self.cameras])
        if self.camera_no and self.camera_no in self.cameras:
            self.devices_combobox.setCurrentText(f"Camera {self.camera_no}")

    def completed(self):
        camera = self.devices_combobox.currentText()
        self.camera_no = int(re.findall(r"\d+", camera)[0])
        self.accept()
        self.close()


if __name__ == "__main__":
    app = QtWidgets.QApplication([])

    dialog = SelectCameraDialog()
    dialog.show()

    app.exec()
