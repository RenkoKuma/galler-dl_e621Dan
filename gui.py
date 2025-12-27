# gui.py
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QTextEdit, QLabel, QApplication
)
from PySide6.QtGui import QPalette, QColor
from PySide6.QtCore import Qt

from downloader import DownloadWorker
import config

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Booru Downloader")
        self.setMinimumSize(900, 700)

        self.apply_dark_theme()

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        # URL Eingabe + Buttons
        top_layout = QHBoxLayout()
        top_layout.setSpacing(8)

        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Link einfügen (z.B. https://e621.net/posts?tags=cat)")
        self.url_input.setMinimumHeight(32)

        self.start_btn = QPushButton("Download starten")
        self.start_btn.setMinimumWidth(140)
        self.start_btn.setMinimumHeight(32)
        self.start_btn.clicked.connect(self.start_download)

        self.abort_btn = QPushButton("Abbrechen")
        self.abort_btn.setMinimumWidth(140)
        self.abort_btn.setMinimumHeight(32)
        self.abort_btn.setEnabled(False)
        self.abort_btn.clicked.connect(self.abort_download)

        top_layout.addWidget(self.url_input, stretch=1)
        top_layout.addWidget(self.start_btn)
        top_layout.addWidget(self.abort_btn)

        main_layout.addLayout(top_layout)

        # Statuszeile
        self.status_label = QLabel("Bereit")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setMinimumHeight(24)
        main_layout.addWidget(self.status_label)

        # Log-Bereich
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMinimumHeight(400)
        main_layout.addWidget(self.log_text)

        self.worker = None

    def start_download(self):
        url = self.url_input.text().strip()
        if not url:
            self.append_log("Keine URL eingegeben.")
            return

        self.start_btn.setEnabled(False)
        self.abort_btn.setEnabled(True)
        self.status_label.setText("Download läuft...")
        self.clear_log()

        self.worker = DownloadWorker(url, config)
        self.worker.log_signal.connect(self.append_log)
        self.worker.finished_signal.connect(self.download_finished)
        self.worker.error_signal.connect(self.download_error)
        # Optional: self.worker.progress_signal.connect(...)

        self.worker.start()

    def abort_download(self):
        if self.worker:
            self.worker.stop()
            self.append_log("Abbruch angefordert...")
            self.abort_btn.setEnabled(False)

    def download_finished(self):
        self.status_label.setText("Download abgeschlossen")
        self.start_btn.setEnabled(True)
        self.abort_btn.setEnabled(False)
        self.worker = None

    def download_error(self, msg):
        self.append_log(f"Fehler: {msg}")
        self.status_label.setText("Fehler beim Download")
        self.start_btn.setEnabled(True)
        self.abort_btn.setEnabled(False)


    def apply_dark_theme(self):
        dark_palette = QPalette()

        dark_palette.setColor(QPalette.Window,           QColor(40, 40, 40))
        dark_palette.setColor(QPalette.WindowText,       QColor(230, 230, 230))
        dark_palette.setColor(QPalette.Base,             QColor(25, 25, 25))
        dark_palette.setColor(QPalette.AlternateBase,    QColor(40, 40, 40))
        dark_palette.setColor(QPalette.ToolTipBase,      QColor(230, 230, 230))
        dark_palette.setColor(QPalette.ToolTipText,      QColor(230, 230, 230))
        dark_palette.setColor(QPalette.Text,             QColor(230, 230, 230))
        dark_palette.setColor(QPalette.Button,           QColor(53, 53, 53))
        dark_palette.setColor(QPalette.ButtonText,       QColor(230, 230, 230))
        dark_palette.setColor(QPalette.BrightText,       QColor(255, 0, 0))
        dark_palette.setColor(QPalette.Link,             QColor(42, 130, 218))
        dark_palette.setColor(QPalette.Highlight,        QColor(42, 130, 218))
        dark_palette.setColor(QPalette.HighlightedText,  QColor(255, 255, 255))
        dark_palette.setColor(QPalette.PlaceholderText,  QColor(180, 180, 180))

        QApplication.instance().setPalette(dark_palette)
        QApplication.instance().setStyle("Fusion")

    def append_log(self, text):
        self.log_text.append(text)
        self.log_text.verticalScrollBar().setValue(self.log_text.verticalScrollBar().maximum())

    def clear_log(self):
        self.log_text.clear()