import qtawesome as qta

from camera_calibration.defs import QtCore, QtWidgets, QtGui, Signal
from camera_calibration.funcs import cvImg_to_qImg, undistort_map
from camera_calibration.groupboxes import LoadIntrinsicGroupbox
from camera_calibration.workers.worker_stream import StreamWorker


class PreviewCameraCalibrationWidget(QtWidgets.QWidget):
    closed = Signal()

    def __init__(self, camera_no, parent=None):
        super().__init__(parent=parent)

        self.setWindowFlags(QtCore.Qt.WindowType.Window)
        self.setWindowTitle(f"Undistort Camera {camera_no}")
        self.setWindowIcon(qta.icon("mdi6.magnify-scan"))

        self.camera_no = camera_no
        self.resize(640, 480)

        layout = QtWidgets.QVBoxLayout(self)

        self.load_intrinsic_groupbox = LoadIntrinsicGroupbox(self)
        self.load_intrinsic_groupbox.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Preferred,
            QtWidgets.QSizePolicy.Policy.Maximum,
        )
        self.load_intrinsic_groupbox.intrinsic_settings_updated.connect(
            self.set_cal_params
        )
        layout.addWidget(self.load_intrinsic_groupbox)

        self.pixmap_label = QtWidgets.QLabel(self)
        self.pixmap_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.pixmap_label.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Ignored,
            QtWidgets.QSizePolicy.Policy.Ignored,
        )
        layout.addWidget(self.pixmap_label)

        self.stream_thread = QtCore.QThread()
        self.stream_worker = StreamWorker(self.camera_no)
        self.stream_worker.moveToThread(self.stream_thread)
        self.stream_thread.started.connect(self.stream_worker.stream)
        self.stream_worker.new_frame.connect(self.set_image)
        self.stream_worker.finished.connect(self.stream_finished)
        self.stream_thread.start()

        self.image = None
        self.pixmap = None

        self.cal_ok, self.map_x, self.map_y = False, None, None

    def set_image(self, image):
        if self.cal_ok:
            self.image = undistort_map(image, self.map_x, self.map_y)
        else:
            self.load_intrinsic_groupbox.set_frame_shape(image.shape)
            self.image = image

        qt_img = cvImg_to_qImg(self.image)
        self.pixmap = QtGui.QPixmap(qt_img)
        self.pixmap_label.setPixmap(
            self.pixmap.scaledToWidth(self.pixmap_label.width())
        )

    def set_cal_params(self, cal_ok, map_x, map_y):
        self.cal_ok, self.map_x, self.map_y = cal_ok, map_x, map_y

    def set_cal_dir(self, path):
        self.load_intrinsic_groupbox.set_dir(path)

    def stream_finished(self):
        self.stream_thread.exit()
        self.stream_worker = None
        self.close()

    def closeEvent(self, event):
        if self.stream_worker is not None:
            self.stream_worker.stop_stream()
            event.ignore()
        else:
            event.accept()
            self.closed.emit()


if __name__ == "__main__":
    app = QtWidgets.QApplication([])
    widget = PreviewCameraCalibrationWidget(1)
    widget.show()

    app.exec()
