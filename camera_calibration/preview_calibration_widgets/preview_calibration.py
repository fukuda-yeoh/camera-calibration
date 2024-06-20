import cv2 as cv
import qtawesome as qta
from camera_calibration.custom_components import DroppableWidget
from camera_calibration.defs import QtCore, QtWidgets, QtGui, Signal
from camera_calibration.funcs import cvImg_to_qImg, undistort_map
from camera_calibration.groupboxes import LoadIntrinsicGroupbox


class PreviewImageCalibrationWidget(QtWidgets.QWidget):
    error_report = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent=parent)

        self.setWindowFlags(QtCore.Qt.WindowType.Window)
        self.setWindowTitle(f"Undistort Image")
        self.setWindowIcon(qta.icon("mdi6.magnify-scan"))

        self.resize(640, 480)

        layout = QtWidgets.QVBoxLayout(self)

        self.load_intrinsic_groupbox = LoadIntrinsicGroupbox(self)
        self.load_intrinsic_groupbox.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Preferred,
            QtWidgets.QSizePolicy.Policy.Maximum,
        )
        self.load_intrinsic_groupbox.intrinsic_settings_updated.connect(
            self.undistort_image
        )
        layout.addWidget(self.load_intrinsic_groupbox)

        self.droppable_widget = DroppableWidget(filetypes=["image"], parent=self)
        self.droppable_widget.setToolTip("Drop image here...")
        self.droppable_widget.item_dropped.connect(self.item_dropped)

        droppable_layout = QtWidgets.QVBoxLayout(self.droppable_widget)
        layout.addWidget(self.droppable_widget)

        self.pixmap_label = QtWidgets.QLabel(self.droppable_widget)
        self.pixmap_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.pixmap_label.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Ignored,
            QtWidgets.QSizePolicy.Policy.Ignored,
        )
        self.pixmap_label.setText("Drop image here...")
        droppable_layout.addWidget(self.pixmap_label)

        self.raw_image = None
        self.image = None
        self.pixmap = None
        self.count = 1

    def set_image(self, image):
        qt_img = cvImg_to_qImg(image)
        self.pixmap = QtGui.QPixmap(qt_img)
        self.pixmap_label.setPixmap(
            self.pixmap.scaledToWidth(self.pixmap_label.width())
        )
        self.image = image

    def undistort_image(self, cal_ok, map_x, map_y):
        if self.raw_image is None:
            return
        if cal_ok:
            img = undistort_map(self.raw_image, map_x=map_x, map_y=map_y)
            self.set_image(img)
        else:
            self.set_image(self.raw_image)

    def item_dropped(self, path):
        img = cv.imread(str(path))
        if img is None:
            self.error_report.emit(f"Could not read {path}")
            return
        self.set_raw_image(img)

    def set_raw_image(self, img):
        self.raw_image = img
        self.load_intrinsic_groupbox.set_frame_shape(img.shape)
        self.load_intrinsic_groupbox.update_intrinsic_cal()

    def set_cal_dir(self, path):
        self.load_intrinsic_groupbox.set_dir(path)

    def resizeEvent(self, event):
        self.pixmap_label.clear()
        self.load_intrinsic_groupbox.update_intrinsic_cal()


if __name__ == "__main__":
    app = QtWidgets.QApplication([])
    widget = PreviewImageCalibrationWidget()
    widget.show()

    app.exec()
