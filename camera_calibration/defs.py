from pathlib import Path

project_name = "camera-calibration"
app_version = "0.1.8"

module_name = project_name.replace("-", "_")

try:
    from PySide6 import QtGui, QtWidgets, QtCore
    from PySide6.QtCore import Signal, Slot

    backend_name = "pyside6"

except ModuleNotFoundError:
    try:
        from PyQt6 import QtGui, QtWidgets, QtCore
        from PyQt6.QtCore import pyqtSignal as Signal, pyqtSlot as Slot

        backend_name = "pyqt6"

    except ModuleNotFoundError:
        from PyQt5 import QtGui, QtWidgets, QtCore
        from PyQt5.QtCore import pyqtSignal as Signal, pyqtSlot as Slot

        backend_name = "pyqt5"


def config_dir() -> Path:
    d = Path.home() / f".{project_name}"
    d.mkdir(exist_ok=True)
    return d


def project_root() -> Path:
    Path(__file__).parent.parent.mkdir(exist_ok=True, parents=True)
    return Path(__file__).parent.parent


def ui_file() -> Path:
    return config_dir() / "camcal_ui_restore.ini"


def log_file() -> Path:
    return config_dir() / f"{project_name}.log"


def resource_dir() -> Path:
    return project_root() / module_name / "resource"
