
# أحمد حجاج أحمد شعبان 20241700022
# محمد رجب محمد قرني 2023170495
import sys
import os
import time
import numpy as np
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                               QPushButton, QLabel, QSlider, QComboBox, QStackedWidget,
                               QFormLayout, QSpinBox, QDoubleSpinBox, QSplitter, QFrame,
                               QSizePolicy, QDialog, QFileDialog, QMessageBox, QScrollArea,
                               QProgressBar)
from PySide6.QtCore import Qt, QTimer, Signal, QRunnable, QObject, QThreadPool
from PySide6.QtGui import QPixmap, QImage, QIcon, QAction, QKeySequence, QFont

import spatialFiltering as sf
import point_operations as po
import frequency_domain as fd

# --- STYLING ---
SLIDER_STYLE = """
    QSlider { border: none; background: transparent; }
    QSlider::groove:horizontal { background: #334155; height: 8px; border-radius: 4px; border: none; }
    QSlider::handle:horizontal { background: #22c55e; width: 20px; height: 20px; margin: -6px 0; border-radius: 10px; border: none; cursor: grab; }
    QSlider::handle:horizontal:hover { background: #2dd46a; }
    QSlider::handle:horizontal:pressed { background: #16a34a; cursor: grabbing; }
"""

ACTION_BTN_STYLE = """
    QPushButton {
        background-color: #1e293b;
        border: 1px solid #475569;
        border-radius: 6px;
        padding: 10px 14px;
        color: #f8fafc;
        font-size: 14px;
        font-weight: 600;
        text-align: center;
    }
    QPushButton:hover {
        background-color: #334155;
        border-color: #64748b;
    }
    QPushButton:pressed {
        background-color: #475569;
    }
    QPushButton:checked {
        background-color: #2563eb;
        border-color: #3b82f6;
        color: white;
        font-weight: bold;
    }
    QPushButton:disabled {
        color: #64748b;
        border-color: #1e293b;
        background-color: #0f172a;
    }
"""

DARK_THEME = """
    QMainWindow, QWidget { 
        background-color: #0f172a; 
        color: #f8fafc; 
        font-family: 'Segoe UI', 'Helvetica Neue', Arial, sans-serif; 
        font-size: 14px; 
    }
    QPushButton { 
        background-color: #1e293b; 
        border: 1px solid #475569; 
        border-radius: 6px;
        padding: 10px 18px; 
        color: #f8fafc; 
        font-size: 14px; 
        font-weight: 500;
        text-align: center; 
    }
    QPushButton:hover { background-color: #334155; border-color: #64748b; }
    QPushButton:pressed { background-color: #475569; }
    QPushButton:disabled { color: #64748b; border-color: #1e293b; background-color: #0f172a; }
    
    QComboBox { 
        background-color: #1e293b; 
        border: 1px solid #475569; 
        border-radius: 6px;
        padding: 8px 12px; 
        color: white; 
        font-size: 15px; 
    }
    QComboBox::drop-down { 
        subcontrol-origin: margin; 
        subcontrol-position: top right; 
        width: 40px;
        border-left: 1px solid #475569; 
        border-top-right-radius: 6px; 
        border-bottom-right-radius: 6px;
        background-color: #334155; 
    }
    QComboBox::down-arrow { 
        image: none; 
        width: 0; height: 0; 
        border-left: 5px solid transparent;
        border-right: 5px solid transparent;
        border-top: 6px solid #22c55e;
        margin-right: 10px;
    }
    QComboBox QAbstractItemView { 
        background-color: #1e293b; 
        selection-background-color: #2563eb; 
        border: 1px solid #475569; 
    }
    
    QSlider { border: none; background: transparent; }
    QSlider::groove:horizontal { background: #334155; height: 8px; border-radius: 4px; border: none; }
    QSlider::handle:horizontal { background: #22c55e; width: 20px; height: 20px; margin: -6px 0; border-radius: 10px; border: none; }
    QSlider::handle:horizontal:hover { background: #2dd46a; }
    QSlider::handle:horizontal:pressed { background: #16a34a; }
    
    QLabel { border: none; background: transparent; font-size: 14px; }
    
    QSpinBox, QDoubleSpinBox { 
        background-color: #1e293b; 
        border: 1px solid #475569; 
        border-radius: 6px; 
        padding: 6px; 
        color: white; 
        font-size: 14px;
    }
    
    QScrollBar:vertical {
        background: rgba(15, 23, 42, 0.35);
        width: 8px;
        margin: 4px 2px 4px 2px;
        border: none;
        border-radius: 4px;
    }
    QScrollBar::handle:vertical {
        background: rgba(148, 163, 184, 0.45);
        border-radius: 4px;
        min-height: 28px;
    }
    QScrollBar::handle:vertical:hover {
        background: rgba(148, 163, 184, 0.75);
    }
    QScrollBar::handle:vertical:pressed {
        background: #22c55e;
    }
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        height: 0px;
        width: 0px;
        background: none;
        border: none;
    }
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
        background: none;
    }

    QScrollBar:horizontal {
        background: rgba(15, 23, 42, 0.35);
        height: 8px;
        margin: 2px 4px 2px 4px;
        border: none;
        border-radius: 4px;
    }
    QScrollBar::handle:horizontal {
        background: rgba(148, 163, 184, 0.45);
        border-radius: 4px;
        min-width: 28px;
    }
    QScrollBar::handle:horizontal:hover {
        background: rgba(148, 163, 184, 0.75);
    }
    QScrollBar::handle:horizontal:pressed {
        background: #22c55e;
    }
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
        height: 0px;
        width: 0px;
        background: none;
        border: none;
    }
    QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {
        background: none;
    }
"""

OP_BUTTON_STYLE = """
    QPushButton {
        background-color: #1e293b; 
        border: 1px solid #475569; 
        border-radius: 8px;
        padding: 12px 16px; 
        color: #f8fafc; 
        font-size: 15px; 
        font-weight: 600;
        text-align: center;
        min-height: 44px;
    }
    QPushButton:hover { background-color: #334155; border-color: #64748b; }
    QPushButton:pressed { background-color: #475569; }
    QPushButton:checked { 
        background-color: #2563eb; 
        border-color: #3b82f6; 
        color: white; 
        font-weight: bold; 
    }
    QPushButton:disabled { color: #64748b; border-color: #1e293b; background-color: #0f172a; }
"""

TOGGLE_BTN_STYLE = """
    QPushButton {
        background-color: #1e293b;
        border: 1px solid #475569;
        border-radius: 6px;
        padding: 8px 16px;
        color: #f8fafc;
        font-size: 14px;
        font-weight: 500;
    }
    QPushButton:hover { background-color: #334155; border-color: #64748b; }
    QPushButton:pressed { background-color: #475569; }
    QPushButton:checked {
        background-color: #2563eb;
        border-color: #3b82f6;
        color: white;
        font-weight: bold;
    }
"""

# --- WORKER ---
class WorkerSignals(QObject):
    finished = Signal(object)
    error = Signal(str)

class DSPWorker(QRunnable):
    def __init__(self, func, name, *args, **kwargs):
        super().__init__()
        self.func = func; self.name = name; self.args = args; self.kwargs = kwargs
        self.signals = WorkerSignals()
    def run(self):
        try:
            self.signals.finished.emit(self.func(*self.args, **self.kwargs))
        except Exception as e:
            self.signals.error.emit(str(e))

# --- UTILS ---
def pixmap_to_numpy(pixmap):
    qimg = pixmap.toImage().convertToFormat(QImage.Format.Format_RGBA8888)
    w, h = qimg.width(), qimg.height()
    arr = np.frombuffer(qimg.constBits(), dtype=np.uint8, count=h * w * 4).reshape(h, w, 4)
    return arr[:, :, :3].copy()

def numpy_to_pixmap(arr):
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    if arr.ndim == 2: arr = np.stack([arr, arr, arr], axis=-1)
    h, w, c = arr.shape
    rgba = np.dstack([arr, np.full((h, w, 1), 255, dtype=np.uint8)]) if c == 3 else arr[:, :, :4]
    rgba = np.ascontiguousarray(rgba)
    qimg = QImage(rgba.data, w, h, w * 4, QImage.Format.Format_RGBA8888)
    return QPixmap.fromImage(qimg.copy())

def numpy_to_list(arr): return arr.tolist()
def list_to_numpy(lst): return np.array(lst, dtype=np.uint8)

# --- TOAST NOTIFICATION ---
class ToastNotification(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(56)
        self.setStyleSheet("""
            QFrame { background-color: #16a34a; border-radius: 8px; border: none; }
            QLabel { color: white; font-size: 15px; font-weight: 600; background: transparent; border: none; padding: 0 16px; }
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 8, 20, 8)
        self.message_label = QLabel("")
        layout.addWidget(self.message_label, stretch=1)
        self.setVisible(False)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.hide_toast)

    def show_toast(self, message, duration=2500):
        self.message_label.setText(message)
        self.setVisible(True)
        self.raise_()
        self._timer.start(duration)

    def hide_toast(self):
        self.setVisible(False)

# --- COMPARE WINDOW ---
class CompareWindow(QDialog):
    def __init__(self, original_pixmap, processed_pixmap, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Compare Images"); self.setStyleSheet(DARK_THEME)
        self.setWindowState(Qt.WindowState.WindowMaximized); self.resize(1600, 1000)
        self.orig_pixmap = original_pixmap; self.proc_pixmap = processed_pixmap
        self.zoom_factor = 1.0; self._syncing = False
        ml = QVBoxLayout(self); ml.setContentsMargins(20, 20, 20, 20)
        hl = QHBoxLayout()
        t = QLabel("<h2 style='font-size: 24px;'>Compare: Original vs Processed</h2>"); t.setStyleSheet("color:#22c55e;border:none;background:transparent;")
        hl.addWidget(t); hl.addStretch()
        zl = QLabel("Zoom:"); zl.setStyleSheet("color:#f8fafc;font-size:16px;border:none;background:transparent;"); hl.addWidget(zl)
        self.zoom_spinbox = QSpinBox(); self.zoom_spinbox.setRange(10, 500); self.zoom_spinbox.setValue(100)
        self.zoom_spinbox.setSuffix("%"); self.zoom_spinbox.setFixedWidth(90)
        self.zoom_spinbox.valueChanged.connect(self.on_zoom_changed); hl.addWidget(self.zoom_spinbox)
        fb = QPushButton("Fit"); fb.clicked.connect(self.fit_to_window); hl.addWidget(fb)
        ml.addLayout(hl); ml.addSpacing(10)
        iw = QWidget(); il = QHBoxLayout(iw); il.setContentsMargins(0, 0, 0, 0)
        oc = QWidget(); ol = QVBoxLayout(oc); ol.setContentsMargins(0, 0, 0, 0)
        ot = QLabel("<h3 style='font-size: 20px;'>Original</h3>"); ot.setAlignment(Qt.AlignmentFlag.AlignCenter); ot.setStyleSheet("border:none;background:transparent;color:#22c55e;")
        ol.addWidget(ot)
        self.orig_scroll = QScrollArea(); self.orig_scroll.setWidgetResizable(False)
        self.orig_scroll.setStyleSheet("border:1px solid #334155;background:#0f172a;")
        self.orig_label = QLabel(); self.orig_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.orig_scroll.setWidget(self.orig_label); ol.addWidget(self.orig_scroll); il.addWidget(oc)
        pc = QWidget(); pl = QVBoxLayout(pc); pl.setContentsMargins(0, 0, 0, 0)
        pt = QLabel("<h3 style='font-size: 20px;'>Processed</h3>"); pt.setAlignment(Qt.AlignmentFlag.AlignCenter); pt.setStyleSheet("border:none;background:transparent;color:#3b82f6;")
        pl.addWidget(pt)
        self.proc_scroll = QScrollArea(); self.proc_scroll.setWidgetResizable(False)
        self.proc_scroll.setStyleSheet("border:1px solid #334155;background:#0f172a;")
        self.proc_label = QLabel(); self.proc_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.proc_scroll.setWidget(self.proc_label); pl.addWidget(self.proc_scroll); il.addWidget(pc)
        ml.addWidget(iw, stretch=1)
        bc = QWidget(); bc.setFixedHeight(70); bl = QHBoxLayout(bc); bl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cb = QPushButton("Continue Editing")
        cb.setStyleSheet("background-color:transparent;border:2px solid #3b82f6;color:#3b82f6;font-weight:bold;font-size:16px;border-radius:6px;padding:10px 24px;")
        cb.clicked.connect(self.accept); bl.addWidget(cb); ml.addWidget(bc)
        self.update_images()
        self.orig_scroll.horizontalScrollBar().valueChanged.connect(lambda v: self._sync(self.proc_scroll.horizontalScrollBar(), v))
        self.orig_scroll.verticalScrollBar().valueChanged.connect(lambda v: self._sync(self.proc_scroll.verticalScrollBar(), v))
        self.proc_scroll.horizontalScrollBar().valueChanged.connect(lambda v: self._sync(self.orig_scroll.horizontalScrollBar(), v))
        self.proc_scroll.verticalScrollBar().valueChanged.connect(lambda v: self._sync(self.orig_scroll.verticalScrollBar(), v))
    def _sync(self, target, value):
        if self._syncing: return
        self._syncing = True; target.setValue(value); self._syncing = False
    def on_zoom_changed(self, value): self.zoom_factor = value / 100.0; self.update_images()
    def fit_to_window(self):
        for lbl, scr, pix in ((self.orig_label, self.orig_scroll, self.orig_pixmap), (self.proc_label, self.proc_scroll, self.proc_pixmap)):
            if pix:
                w = scr.viewport().width() - 20; h = scr.viewport().height() - 20
                if w > 0 and h > 0:
                    s = pix.scaled(w, h, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                    lbl.setPixmap(s); lbl.setFixedSize(s.size())
    def update_images(self):
        if self.orig_pixmap:
            w = int(self.orig_pixmap.width() * self.zoom_factor); h = int(self.orig_pixmap.height() * self.zoom_factor)
            s = self.orig_pixmap.scaled(w, h, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.orig_label.setPixmap(s); self.orig_label.setFixedSize(s.size())
        if self.proc_pixmap:
            w = int(self.proc_pixmap.width() * self.zoom_factor); h = int(self.proc_pixmap.height() * self.zoom_factor)
            s = self.proc_pixmap.scaled(w, h, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.proc_label.setPixmap(s); self.proc_label.setFixedSize(s.size())
        else:
            self.proc_label.setText("<h3 style='color:#94a3b8'>No Changes Applied</h3>"); self.proc_label.setFixedSize(400, 300)

# --- SPECTRUM VIEWER WINDOW ---
class SpectrumViewerWindow(QDialog):
    def __init__(self, spectrum_pixmap, title="Magnitude Spectrum", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title); self.setStyleSheet(DARK_THEME)
        self.setWindowState(Qt.WindowState.WindowMaximized); self.resize(1400, 900)
        layout = QVBoxLayout(self); layout.setContentsMargins(20, 20, 20, 20)
        tl = QLabel(f"<h2 style='font-size: 22px;'>{title}</h2>")
        tl.setAlignment(Qt.AlignmentFlag.AlignCenter); tl.setStyleSheet("color:#22c55e;border:none;background:transparent;")
        layout.addWidget(tl)
        self.image_display = QLabel(); self.image_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_display.setStyleSheet("background-color:#1e293b;border:1px solid #334155;border-radius:8px;")
        self.image_display.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        if spectrum_pixmap:
            self.image_display.setPixmap(spectrum_pixmap.scaled(1200, 800, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        layout.addWidget(self.image_display, stretch=1)
        bc = QWidget(); bl = QHBoxLayout(bc); bl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cb = QPushButton("Close"); cb.setStyleSheet("background-color:#334155;border:1px solid #475569;color:white;font-weight:bold;font-size:15px;padding:10px 32px;border-radius:6px;")
        cb.clicked.connect(self.accept); bl.addWidget(cb); layout.addWidget(bc)

# --- CANVAS ---
class CanvasWidget(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background-color:#1e293b;border:1px solid #334155;border-radius:8px;")
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.image_label = QLabel("Double-click to open an image")
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setStyleSheet("color:#94a3b8;font-size:18px;font-weight:500;border:none;background:transparent;")
        self.image_label.setWordWrap(True)
        self.scroll_area = QScrollArea(); self.scroll_area.setWidget(self.image_label); self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("border:none;background:transparent;")
        layout = QVBoxLayout(self); layout.setContentsMargins(10, 10, 10, 10); layout.addWidget(self.scroll_area)
        self.current_image = None; self._on_image_loaded = None

        self.loading_overlay = QFrame(self)
        self.loading_overlay.setStyleSheet("background-color: rgba(15, 23, 42, 0.9); border-radius: 8px;")
        self.loading_overlay.setVisible(False)
        ol = QVBoxLayout(self.loading_overlay); ol.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.loading_label = QLabel("Processing...")
        self.loading_label.setStyleSheet("color:#22c55e;font-size:20px;font-weight:bold;border:none;background:transparent;")
        self.loading_label.setAlignment(Qt.AlignmentFlag.AlignCenter); ol.addWidget(self.loading_label)
        self.loading_progress = QProgressBar(); self.loading_progress.setRange(0, 0)
        self.loading_progress.setStyleSheet("QProgressBar{border:2px solid #334155;border-radius:5px;background:#1e293b;color:white;font-weight:bold;}QProgressBar::chunk{background:#22c55e;}")
        self.loading_progress.setFixedWidth(300); ol.addWidget(self.loading_progress)
        self.loading_time_label = QLabel("Elapsed: 0s")
        self.loading_time_label.setStyleSheet("color:#94a3b8;font-size:16px;border:none;background:transparent;")
        self.loading_time_label.setAlignment(Qt.AlignmentFlag.AlignCenter); ol.addWidget(self.loading_time_label)
        self._loading_timer = QTimer(); self._loading_timer.timeout.connect(self._update_loading_time); self._loading_start = 0

    def _update_loading_time(self): self.loading_time_label.setText(f"Elapsed: {int(time.time() - self._loading_start)}s")
    def show_loading(self): self.loading_overlay.setVisible(True); self.loading_overlay.raise_(); self._loading_start = time.time(); self._loading_timer.start(1000); self._resize_overlay()
    def hide_loading(self): self.loading_overlay.setVisible(False); self._loading_timer.stop()
    def _resize_overlay(self): self.loading_overlay.setGeometry(self.scroll_area.geometry())
    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton: self.open_image_dialog()
    def open_image_dialog(self):
        fp, _ = QFileDialog.getOpenFileName(self, "Open Image", "", "Image Files (*.png *.jpg *.jpeg *.bmp *.gif *.tiff)")
        if fp:
            pm = QPixmap(fp)
            if not pm.isNull():
                self.set_image(pm)
                if self._on_image_loaded: self._on_image_loaded(fp, pm)
            else: self.image_label.setText("Failed to load image")
    def set_image(self, pixmap): self.current_image = pixmap; self.image_label.setText(""); self.fit_to_screen()
    def fit_to_screen(self):
        if self.current_image is None: return
        self.scroll_area.setWidgetResizable(True)
        w = self.scroll_area.viewport().width(); h = self.scroll_area.viewport().height()
        if w <= 0 or h <= 0: return
        s = self.current_image.scaled(w, h, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        self.image_label.setPixmap(s); self.image_label.setFixedSize(s.size())
    def set_zoom(self, factor):
        if self.current_image is None: return
        self.scroll_area.setWidgetResizable(False)
        w = int(self.current_image.width() * factor); h = int(self.current_image.height() * factor)
        s = self.current_image.scaled(w, h, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        self.image_label.setPixmap(s); self.image_label.setFixedSize(s.size())
    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.scroll_area.widgetResizable(): QTimer.singleShot(0, self.fit_to_screen)
        if self.loading_overlay.isVisible(): self._resize_overlay()

# --- MAIN WINDOW ---
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Image Processing Studio — v2.3"); self.resize(1400, 900); self.setStyleSheet(DARK_THEME)
        self.BTN_PRIMARY_STYLE = "background-color:#2563eb;border:1px solid #3b82f6;border-radius:6px;color:white;font-weight:bold;padding:10px 24px;font-size:15px;"
        self.BTN_COMPARE_STYLE = "background-color:#7c3aed;border:1px solid #8b5cf6;border-radius:6px;color:white;font-weight:bold;padding:12px 24px;font-size:16px;"
        self.BTN_APPLY_GREEN = "background-color:#16a34a;border:1px solid #22c55e;border-radius:6px;color:white;font-weight:bold;padding:10px 24px;font-size:15px;"

        self.original_pixmap = None
        self.long_term_history = []
        self.short_term_history = []
        self.current_step = -1
        self.redo_stack = []
        self.current_operation_type = None
        self._preview_timer = QTimer(self); self._preview_timer.setSingleShot(True)
        self._preview_timer.timeout.connect(self._compute_pending_preview)
        self._pending_preview = None
        self._is_busy = False
        self.point_invert = False; self.point_grayscale = False
        self.edge_on = False
        self.freq_filter_type = 'low'
        self.freq_filter_kind = 'gaussian'
        self.freq_order = 2
        self.threadpool = QThreadPool(); self._workers = []
        self._original_status_text = "No image chosen yet"

        self.canvas = CanvasWidget(); self.canvas._on_image_loaded = self._on_image_loaded

        ua = QAction("Undo", self); ua.setShortcut(QKeySequence("Ctrl+Z")); ua.setShortcutContext(Qt.ShortcutContext.WindowShortcut); ua.triggered.connect(self.undo); self.addAction(ua)
        ra = QAction("Redo", self); ra.setShortcut(QKeySequence("Ctrl+Y")); ra.setShortcutContext(Qt.ShortcutContext.WindowShortcut); ra.triggered.connect(self.redo); self.addAction(ra)

        central = QWidget(); self.setCentralWidget(central)
        root = QVBoxLayout(central); root.setContentsMargins(0, 0, 0, 0); root.setSpacing(0)

        # TOP BAR
        tb = QHBoxLayout(); tb.setContentsMargins(20, 12, 20, 12)
        self.status_label = QLabel("No image chosen yet"); self.status_label.setStyleSheet("color:#94a3b8;font-size:15px;font-weight:500;border:none;background:transparent;")
        tb.addWidget(self.status_label); tb.addStretch()
        fb = QPushButton("Fit"); fb.clicked.connect(self.canvas.fit_to_screen); tb.addWidget(fb)
        self.zoom_spinbox = QSpinBox(); self.zoom_spinbox.setRange(10, 500); self.zoom_spinbox.setValue(100)
        self.zoom_spinbox.setSuffix("%"); self.zoom_spinbox.setFixedWidth(90)
        self.zoom_spinbox.valueChanged.connect(self.on_zoom_changed); tb.addWidget(self.zoom_spinbox)
        tb.addSpacing(24)
        self.undo_btn = QPushButton("Undo"); self.undo_btn.clicked.connect(self.undo); self.undo_btn.setEnabled(False); tb.addWidget(self.undo_btn)
        self.redo_btn = QPushButton("Redo"); self.redo_btn.clicked.connect(self.redo); self.redo_btn.setEnabled(False); tb.addWidget(self.redo_btn)
        tb.addSpacing(24)
        self.discard_btn = QPushButton("Discard Changes")
        self.discard_btn.setStyleSheet("background-color:#ef4444;border:1px solid #f87171;border-radius:6px;color:white;font-weight:bold;padding:10px 24px;font-size:15px;")
        self.discard_btn.clicked.connect(self.discard_changes)
        self.discard_btn.setEnabled(False)
        tb.addWidget(self.discard_btn)
        sb = QPushButton("Export"); sb.setStyleSheet(self.BTN_PRIMARY_STYLE); sb.clicked.connect(self.save_image); tb.addWidget(sb)
        tw = QWidget(); tw.setFixedHeight(60); tw.setStyleSheet("background-color:#0f172a;border-bottom:1px solid #334155;")
        tw.setLayout(tb); root.addWidget(tw)

        # TOAST
        self.toast = ToastNotification(central)
        root.addWidget(self.toast)

        # MAIN SPLITTER
        hsplit = QSplitter(Qt.Orientation.Horizontal); root.addWidget(hsplit, stretch=1)

        # LEFT: just the canvas
        lw = QWidget(); ll = QVBoxLayout(lw); ll.setContentsMargins(0, 0, 0, 0); ll.setSpacing(0)
        ll.addWidget(self.canvas)
        hsplit.addWidget(lw)

        # RIGHT: operations
        rw = QWidget(); rw.setMinimumWidth(340); rw.setMaximumWidth(550); rw.setStyleSheet("background-color:#0f172a;border-left:1px solid #334155;")
        rl = QVBoxLayout(rw); rl.setContentsMargins(16, 14, 16, 14); rl.setSpacing(10)
        cb = QPushButton("Compare With Original"); cb.setStyleSheet(self.BTN_COMPARE_STYLE); cb.clicked.connect(self.toggle_compare); rl.addWidget(cb)
      
        self.ops_header = QLabel("<h2 style='font-size: 20px; font-weight: bold; margin: 2px 0;'>Operations</h2>"); self.ops_header.setStyleSheet("border:none;background:transparent;color:#f8fafc;"); rl.addWidget(self.ops_header)
        
        self.menu_widget = QWidget()
        self.menu_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        mlay = QVBoxLayout(self.menu_widget); mlay.setContentsMargins(0, 0, 4, 0); mlay.setSpacing(10)
        self.point_btn = QPushButton("Point Operations"); self.point_btn.setCheckable(True); self.point_btn.setStyleSheet(OP_BUTTON_STYLE); self.point_btn.clicked.connect(lambda: self.select_operation('point')); mlay.addWidget(self.point_btn)
        self.spatial_btn = QPushButton("Spatial Filtering"); self.spatial_btn.setCheckable(True); self.spatial_btn.setStyleSheet(OP_BUTTON_STYLE); self.spatial_btn.clicked.connect(lambda: self.select_operation('spatial')); mlay.addWidget(self.spatial_btn)
        self.frequency_btn = QPushButton("Frequency-Domain"); self.frequency_btn.setCheckable(True); self.frequency_btn.setStyleSheet(OP_BUTTON_STYLE); self.frequency_btn.clicked.connect(lambda: self.select_operation('frequency')); mlay.addWidget(self.frequency_btn)
        self.histogram_btn = QPushButton("Histogram Processing"); self.histogram_btn.setCheckable(True); self.histogram_btn.setStyleSheet(OP_BUTTON_STYLE); self.histogram_btn.clicked.connect(lambda: self.select_operation('histogram')); mlay.addWidget(self.histogram_btn)
        self.geometric_btn = QPushButton("Geometric Transformations"); self.geometric_btn.setCheckable(True); self.geometric_btn.setStyleSheet(OP_BUTTON_STYLE); self.geometric_btn.clicked.connect(lambda: self.select_operation('geometric')); mlay.addWidget(self.geometric_btn)
        mlay.addStretch()

        self.menu_scroll = QScrollArea()
        self.menu_scroll.setWidgetResizable(True)
        self.menu_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.menu_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.menu_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.menu_scroll.setStyleSheet("background: transparent; border: none;")
        self.menu_scroll.setWidget(self.menu_widget)
        rl.addWidget(self.menu_scroll, stretch=1)
        
        self.back_btn = QPushButton("Back to Operations")
        self.back_btn.setStyleSheet("background-color:#334155;border:1px solid #64748b;color:#f8fafc;font-weight:bold;padding:12px 20px;border-radius:6px;text-align:left;font-size:15px;")
        self.back_btn.clicked.connect(self.back_to_menu)
        self.back_btn.setVisible(False)
        rl.addWidget(self.back_btn)
        
        self.stacked_controls = QStackedWidget()
        self.stacked_controls.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.stacked_controls.addWidget(self.create_point_ops_page())
        self.stacked_controls.addWidget(self.create_spatial_page())
        self.stacked_controls.addWidget(self.create_frequency_page())
        self.stacked_controls.addWidget(self.create_histogram_page())
        self.stacked_controls.addWidget(self.create_geometric_page())

        self.controls_scroll = QScrollArea()
        self.controls_scroll.setWidgetResizable(True)
        self.controls_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.controls_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.controls_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.controls_scroll.setStyleSheet("background: transparent; border: none;")
        self.controls_scroll.setWidget(self.stacked_controls)
        self.controls_scroll.setVisible(False)
        rl.addWidget(self.controls_scroll, stretch=1)

        hsplit.addWidget(rw); hsplit.setSizes([1000, 400]); hsplit.setHandleWidth(10)
        for wt in (QPushButton,):
            for w in self.findChildren(wt): w.setCursor(Qt.CursorShape.PointingHandCursor)

        self.refresh_history_ui()

    # --- STATE HELPERS FOR UNDO/REDO & APPLY BUTTONS ---
    def _has_non_default_point_state(self) -> bool:
        return (
            self.brightness_slider.value() != 0
            or self.contrast_slider.value() != 100
            or self.gamma_slider.value() != 10
            or self.threshold_slider.value() != 128
            or self.point_invert
            or self.point_grayscale
        )

    def _has_non_default_spatial_state(self) -> bool:
        return (
            self.mean_slider.value() != 3
            or self.gaussian_slider.value() != 3
            or self.sharpen_slider.value() != 50
            or self.edge_on
        )

    def _refresh_apply_buttons(self):
        can_use = self.original_pixmap is not None and not self._is_busy
        has_point = can_use and (bool(self.short_term_history) or self._has_non_default_point_state())
        has_spatial = can_use and (bool(self.short_term_history) or self._has_non_default_spatial_state())

        if hasattr(self, "apply_point_btn"):
            self.apply_point_btn.setEnabled(has_point)
            self.apply_point_btn.setStyleSheet(self.BTN_APPLY_GREEN if has_point else self.BTN_PRIMARY_STYLE)

        if hasattr(self, "apply_spatial_btn"):
            self.apply_spatial_btn.setEnabled(has_spatial)
            self.apply_spatial_btn.setStyleSheet(self.BTN_APPLY_GREEN if has_spatial else self.BTN_PRIMARY_STYLE)

    def get_widget_state(self):
        return {
            'brightness': self.brightness_slider.value(),
            'contrast': self.contrast_slider.value(),
            'gamma': self.gamma_slider.value(),
            'threshold': self.threshold_slider.value(),
            'invert': self.point_invert,
            'grayscale': self.point_grayscale,
            'mean': self.mean_slider.value(),
            'gaussian': self.gaussian_slider.value(),
            'sharpen': self.sharpen_slider.value(),
            'edge': self.edge_on,
            'freq_type': self.freq_filter_type,
            'freq_kind': self.freq_filter_kind,
            'freq_cutoff': self.freq_cutoff_slider.value(),
            'freq_order': self.freq_order_spin.value(),
        }

    def set_widget_state(self, state):
        if not state:
            self.reset_point_ops()
            self.reset_spatial()
            self.reset_frequency()
            self._refresh_apply_buttons()
            return

        sliders = [self.brightness_slider, self.contrast_slider, self.gamma_slider, 
                   self.threshold_slider, self.mean_slider, self.gaussian_slider, self.sharpen_slider,
                   self.freq_cutoff_slider]
        for s in sliders: s.blockSignals(True)
        self.freq_order_spin.blockSignals(True)

        self.brightness_slider.setValue(state.get('brightness', 0))
        self.contrast_slider.setValue(state.get('contrast', 100))
        self.gamma_slider.setValue(state.get('gamma', 10))
        self.threshold_slider.setValue(state.get('threshold', 128))
        self.mean_slider.setValue(state.get('mean', 3))
        self.gaussian_slider.setValue(state.get('gaussian', 3))
        self.sharpen_slider.setValue(state.get('sharpen', 50))
        self.freq_cutoff_slider.setValue(state.get('freq_cutoff', 50))
        self.freq_order_spin.setValue(state.get('freq_order', 2))
        
        self.point_invert = state.get('invert', False)
        self.point_grayscale = state.get('grayscale', False)
        self.edge_on = state.get('edge', False)
        if hasattr(self, 'edge_btn'):
            self.edge_btn.setChecked(self.edge_on)
        self.freq_filter_type = state.get('freq_type', 'low')
        self.freq_filter_kind = state.get('freq_kind', 'gaussian')

        self.brightness_upd(state.get('brightness', 0))
        self.contrast_upd(state.get('contrast', 100))
        self.gamma_upd(state.get('gamma', 10))
        self.threshold_upd(state.get('threshold', 128))
        self.mean_upd(state.get('mean', 3))
        self.gaussian_upd(state.get('gaussian', 3))
        self.sharpen_upd(state.get('sharpen', 50))
        self.freq_cutoff_upd(state.get('freq_cutoff', 50))

        self.freq_low_btn.setChecked(self.freq_filter_type == 'low')
        self.freq_high_btn.setChecked(self.freq_filter_type == 'high')
        self.freq_gaussian_btn.setChecked(self.freq_filter_kind == 'gaussian')
        self.freq_butterworth_btn.setChecked(self.freq_filter_kind == 'butterworth')
        self.freq_ideal_btn.setChecked(self.freq_filter_kind == 'ideal')
        self._update_freq_order_visibility()

        for s in sliders: s.blockSignals(False)
        self.freq_order_spin.blockSignals(False)
        self._refresh_apply_buttons()

    def _update_freq_order_visibility(self):
        is_butterworth = self.freq_filter_kind == 'butterworth'
        self.freq_order_row.setVisible(is_butterworth)

    def select_operation(self, op_type):
        if self.original_pixmap is None:
            QMessageBox.warning(self, "No Image", "Please open an image first."); return
        for btn in self.op_buttons_list(): btn.setChecked(False)
        op_map = {'point': self.point_btn, 'spatial': self.spatial_btn, 'frequency': self.frequency_btn,
                  'histogram': self.histogram_btn, 'geometric': self.geometric_btn}
        idx_map = {'point': 0, 'spatial': 1, 'frequency': 2, 'histogram': 3, 'geometric': 4}
        op_map[op_type].setChecked(True)
        self.current_operation_type = op_type
        self.menu_scroll.setVisible(False); self.back_btn.setVisible(True)
        self.controls_scroll.setVisible(True); self.stacked_controls.setCurrentIndex(idx_map[op_type])
        title = op_map[op_type].text()
        self.ops_header.setText(f"<h2 style='font-size: 20px; font-weight: bold; margin: 2px 0;'>{title}</h2>")
        self._refresh_apply_buttons()

    def back_to_menu(self):
        self.reset_current_session()
        for btn in self.op_buttons_list(): btn.setChecked(False)
        self.current_operation_type = None
        self.controls_scroll.setVisible(False); self.back_btn.setVisible(False)
        self.menu_scroll.setVisible(True); self.ops_header.setText("<h2 style='font-size: 20px; font-weight: bold; margin: 2px 0;'>Operations</h2>")

    def op_buttons_list(self):
        return [self.point_btn, self.spatial_btn, self.frequency_btn, self.histogram_btn, self.geometric_btn]

    def keyPressEvent(self, event):
        if event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            if event.key() == Qt.Key.Key_Z: self.undo(); event.accept(); return
            elif event.key() == Qt.Key.Key_Y: self.redo(); event.accept(); return
        super().keyPressEvent(event)

    def refresh_history_ui(self):
        n_long = len(self.long_term_history); n_short = len(self.short_term_history)
        self.undo_btn.setEnabled(n_short > 0 or self.current_step >= 0)
        self.redo_btn.setEnabled(len(self.redo_stack) > 0)
        self.discard_btn.setEnabled(n_long > 0 or n_short > 0)
        if n_short > 0: self.undo_btn.setToolTip(f"Undo last session change: {self.short_term_history[-1][1]}")
        elif self.current_step >= 0: self.undo_btn.setToolTip(f"Undo last committed: {self.long_term_history[self.current_step][1]}")
        else: self.undo_btn.setToolTip("Nothing to undo")
        if self.redo_stack: self.redo_btn.setToolTip(f"Redo: {self.redo_stack[-1][1][1]}")
        else: self.redo_btn.setToolTip("Nothing to redo")
        self._refresh_apply_buttons()

    def _on_image_loaded(self, fp, pm):
        self._original_status_text = os.path.basename(fp)
        self.status_label.setText(self._original_status_text)
        self.original_pixmap = pm
        self.long_term_history = []; self.short_term_history = []
        self.current_step = -1; self.redo_stack = []
        self.point_invert = False; self.point_grayscale = False
        self.edge_on = False
        if hasattr(self, 'edge_btn'):
            self.edge_btn.setChecked(False)
        self.freq_filter_type = 'low'; self.freq_filter_kind = 'gaussian'; self.freq_order = 2
        self.canvas.set_image(pm)
        self.refresh_history_ui()

    def _get_base_for_render(self):
        if self.current_step >= 0 and self.current_step < len(self.long_term_history):
            return self.long_term_history[self.current_step][0]
        return self.original_pixmap

    def _add_to_short_term(self, name, pixmap):
        state = self.get_widget_state()
        self.short_term_history.append((pixmap, name, state))
        self.canvas.set_image(pixmap)
        self.refresh_history_ui()

    def _commit_short_to_long(self):
        if not self.short_term_history: return
        names = [name for _, name, _ in self.short_term_history]
        prefix = {'point': 'Point', 'spatial': 'Spatial', 'frequency': 'Frequency'}.get(self.current_operation_type, 'Operation')
        combined_name = f"{prefix} ({', '.join(names)})"
        final_pixmap = self.short_term_history[-1][0]
        final_state = self.short_term_history[-1][2]
        if self.current_step < len(self.long_term_history) - 1:
            self.long_term_history = self.long_term_history[:self.current_step + 1]
        self.long_term_history.append((final_pixmap, combined_name, final_state))
        self.current_step = len(self.long_term_history) - 1
        self.short_term_history.clear(); self.redo_stack.clear()
        self.refresh_history_ui()

    def undo(self):
        if self.short_term_history:
            last = self.short_term_history.pop(); self.redo_stack.append(('short', last))
            if self.short_term_history:
                prev_state = self.short_term_history[-1][2]
            else:
                if self.current_step >= 0:
                    prev_state = self.long_term_history[self.current_step][2]
                else:
                    prev_state = None
            self.set_widget_state(prev_state)
            self.canvas.set_image(self.short_term_history[-1][0] if self.short_term_history else self._get_base_for_render())
            self.refresh_history_ui(); return
        if self.current_step >= 0:
            last = self.long_term_history.pop(); self.current_step -= 1; self.redo_stack.append(('long', last))
            if self.current_step >= 0:
                prev_state = self.long_term_history[self.current_step][2]
            else:
                prev_state = None
            self.set_widget_state(prev_state)
            self.canvas.set_image(self.long_term_history[self.current_step][0] if self.current_step >= 0 else self.original_pixmap)
            self.refresh_history_ui()

    def redo(self):
        if not self.redo_stack: return
        action_type, data = self.redo_stack.pop()
        if action_type == 'short':
            self.short_term_history.append(data)
            self.set_widget_state(data[2])
            self.canvas.set_image(data[0])
        else:
            self.long_term_history.append(data)
            self.current_step = len(self.long_term_history) - 1
            self.set_widget_state(data[2])
            self.canvas.set_image(data[0])
        self.refresh_history_ui()

    def discard_changes(self):
        self.reset_point_ops(); self.reset_spatial(); self.reset_frequency(); self.reset_histogram(); self.reset_geometric()
        self.long_term_history = []; self.short_term_history = []
        self.current_step = -1; self.redo_stack = []
        self.point_invert = False; self.point_grayscale = False
        self.edge_on = False
        if hasattr(self, 'edge_btn'):
            self.edge_btn.setChecked(False)
        self.freq_filter_type = 'low'; self.freq_filter_kind = 'gaussian'; self.freq_order = 2
        if self.original_pixmap is not None: self.canvas.set_image(self.original_pixmap)
        self.apply_point_btn.setEnabled(False); self.apply_point_btn.setStyleSheet(self.BTN_PRIMARY_STYLE)
        self.apply_spatial_btn.setEnabled(False); self.apply_spatial_btn.setStyleSheet(self.BTN_PRIMARY_STYLE)
        self.apply_freq_btn.setEnabled(False); self.apply_freq_btn.setStyleSheet(self.BTN_PRIMARY_STYLE)
        self.refresh_history_ui()

    def on_zoom_changed(self, v): self.canvas.set_zoom(v / 100.0)
    def save_image(self):
        if self.canvas.current_image is None: return
        fp, _ = QFileDialog.getSaveFileName(self, "Export Image", "", "PNG (*.png);;JPEG (*.jpg *.jpeg);;BMP (*.bmp)")
        if fp:
            if not any(fp.lower().endswith(e) for e in ['.png', '.jpg', '.jpeg', '.bmp']): fp += '.png'
            self.canvas.current_image.save(fp)
    def toggle_compare(self):
        if self.original_pixmap is None:
            QMessageBox.warning(self, "No Image", "Please open an image first."); return
        proc = self.short_term_history[-1][0] if self.short_term_history else self.canvas.current_image
        self.compare_window = CompareWindow(self.original_pixmap, proc, self); self.compare_window.exec()

    def make_slider_row(self, mn, mx, dflt, scale=1.0, suffix="", step=1):
        c = QWidget(); h = QHBoxLayout(c); h.setContentsMargins(0, 0, 0, 0); h.setSpacing(12)
        s = QSlider(Qt.Orientation.Horizontal); s.setRange(mn, mx); s.setValue(dflt); s.setSingleStep(step); s.setStyleSheet(SLIDER_STYLE)
        s.setCursor(Qt.CursorShape.PointingHandCursor)
        v = QLabel(); v.setMinimumWidth(60); v.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        v.setStyleSheet("color:#22c55e;font-weight:bold;font-size:16px;border:none;background:transparent;")
        def upd(val): v.setText((f"{val / scale:.1f}" if scale != 1.0 else f"{val}") + suffix)
        s.valueChanged.connect(upd); upd(dflt); h.addWidget(s); h.addWidget(v)
        return c, s, v, upd

    def _show_loading(self): self.canvas.show_loading()
    def _hide_loading(self): self.canvas.hide_loading()
    def _set_not_busy(self):
        self._is_busy = False
        self._refresh_apply_buttons()
    def _show_coming_soon(self, f): QMessageBox.information(self, "Coming Soon", f"{f} will be implemented in the upcoming milestone.")
    def show_toast(self, message, duration=2500): self.toast.show_toast(message, duration)

    def _schedule(self, kind, sub):
        if self._is_busy: return
        self._pending_preview = (kind, sub); self._preview_timer.start(120)

    def _compute_pending_preview(self):
        if self._pending_preview is None: return
        kind, sub = self._pending_preview; self._pending_preview = None
        if kind == 'point': self._render_point()
        elif kind == 'spatial': self._render_spatial()

    # ========== POINT OPS ==========
    def _render_point(self):
        base = self._get_base_for_render()
        if base is None: return
        self._is_busy = True; self._show_loading()
        b = self.brightness_slider.value(); cf = self.contrast_slider.value() / 100.0
        g = self.gamma_slider.value() / 10.0; th = self.threshold_slider.value()
        inv = self.point_invert; gs = self.point_grayscale
        def task():
            arr = pixmap_to_numpy(base); lst = numpy_to_list(arr)
            if b != 0: lst = po.adjust_brightness(lst, b)
            if cf != 1.0: lst = po.adjust_contrast(lst, cf)
            if g != 1.0: lst = po.gamma_correction(lst, g)
            if th != 128: lst = po.image_thresholding(lst, th)
            if inv: lst = po.image_negative(lst)
            if gs: lst = po.convert_to_grayscale(lst)
            return list_to_numpy(lst)
        w = DSPWorker(task, "point")
        w.signals.finished.connect(lambda arr: self._on_point_render_done(arr, b, cf, g, th, inv, gs))
        w.signals.error.connect(lambda e: (QMessageBox.critical(self, "Error", e), self._hide_loading(), self._set_not_busy()))
        self._workers.append(w); self.threadpool.start(w)

    def _on_point_render_done(self, arr, b, cf, g, th, inv, gs):
        self._set_not_busy(); self._hide_loading()
        if arr is None: return
        parts = []
        if b != 0: parts.append(f"Brightness ({b:+d})")
        if abs(cf - 1.0) > 1e-6: parts.append(f"Contrast ({cf:.2f}x)")
        if abs(g - 1.0) > 1e-6: parts.append(f"Gamma ({g:.1f})")
        if th != 128: parts.append(f"Threshold ({th})")
        if inv: parts.append("Invert")
        if gs: parts.append("Grayscale")
        self._add_to_short_term(", ".join(parts) if parts else "Point", numpy_to_pixmap(arr))
        self.apply_point_btn.setEnabled(True); self.apply_point_btn.setStyleSheet(self.BTN_APPLY_GREEN)

    def apply_point_filter(self):
        if not self.short_term_history and self._has_non_default_point_state():
            pm = self.canvas.current_image if self.canvas.current_image is not None else self._get_base_for_render()
            if pm is not None:
                self._add_to_short_term("Point", pm)
        if not self.short_term_history:
            self.show_toast("Warning: Adjust a slider first")
            return
        self._commit_short_to_long(); self.reset_point_ops()
        self.show_toast("Point operation applied successfully")
        self.back_to_menu()

    def create_point_ops_page(self):
        p = QWidget(); lay = QVBoxLayout(p); lay.setContentsMargins(16, 16, 16, 16); lay.setSpacing(16)
        lay.addWidget(QLabel("<b style='color:#22c55e;font-size:18px;'>Intensity Adjustments</b>"))
        f = QFormLayout()
        c, self.brightness_slider, self.brightness_label, self.brightness_upd = self.make_slider_row(-100, 100, 0); f.addRow("Brightness:", c)
        c, self.contrast_slider, self.contrast_label, self.contrast_upd = self.make_slider_row(1, 200, 100, scale=100.0, suffix="x"); f.addRow("Contrast:", c)
        c, self.gamma_slider, self.gamma_label, self.gamma_upd = self.make_slider_row(1, 50, 10, scale=10.0); f.addRow("Gamma:", c)
        lay.addLayout(f); lay.addSpacing(16)
        lay.addWidget(QLabel("<b style='color:#22c55e;font-size:18px;'>Thresholding</b>"))
        tf = QFormLayout()
        c, self.threshold_slider, self.threshold_label, self.threshold_upd = self.make_slider_row(0, 255, 128); tf.addRow("Threshold:", c)
        lay.addLayout(tf); lay.addSpacing(16)
        lay.addWidget(QLabel("<b style='color:#22c55e;font-size:18px;'>Conversions & Effects</b>"))
        bl = QHBoxLayout()
        bi = QPushButton("Invert"); bi.setStyleSheet(ACTION_BTN_STYLE); bi.clicked.connect(self.toggle_invert); bl.addWidget(bi)
        bg = QPushButton("Grayscale"); bg.setStyleSheet(ACTION_BTN_STYLE); bg.clicked.connect(self.toggle_grayscale); bl.addWidget(bg)
        lay.addLayout(bl); lay.addSpacing(16)
        r = QPushButton("Reset"); r.setStyleSheet("background-color:#ef4444;border:1px solid #f87171;border-radius:6px;color:white;font-weight:bold;padding:10px 24px;font-size:15px;")
        r.clicked.connect(self.reset_current_session); lay.addWidget(r)
        self.apply_point_btn = QPushButton("Apply Point Operation"); self.apply_point_btn.setStyleSheet(self.BTN_PRIMARY_STYLE)
        self.apply_point_btn.setEnabled(False); self.apply_point_btn.clicked.connect(self.apply_point_filter); lay.addWidget(self.apply_point_btn)
        lay.addStretch()
        for s, k in [(self.brightness_slider, 'brightness'), (self.contrast_slider, 'contrast'), (self.gamma_slider, 'gamma'), (self.threshold_slider, 'threshold')]:
            s.valueChanged.connect(lambda _v, kk=k: self._schedule('point', kk))
        return p

    def reset_current_session(self):
        self.short_term_history.clear(); self.redo_stack.clear()
        self.reset_point_ops(); self.reset_spatial(); self.reset_frequency()
        self.canvas.set_image(self._get_base_for_render())
        self.refresh_history_ui()

    def reset_point_ops(self):
        for s in (self.brightness_slider, self.contrast_slider, self.gamma_slider, self.threshold_slider): s.blockSignals(True)
        self.brightness_slider.setValue(0); self.contrast_slider.setValue(100)
        self.gamma_slider.setValue(10); self.threshold_slider.setValue(128)
        self.brightness_upd(0); self.contrast_upd(100); self.gamma_upd(10); self.threshold_upd(128)
        for s in (self.brightness_slider, self.contrast_slider, self.gamma_slider, self.threshold_slider): s.blockSignals(False)
        self.point_invert = False; self.point_grayscale = False
        self.apply_point_btn.setEnabled(False); self.apply_point_btn.setStyleSheet(self.BTN_PRIMARY_STYLE)

    def toggle_invert(self): self.point_invert = not self.point_invert; self._schedule('point', 'invert')
    def toggle_grayscale(self): self.point_grayscale = not self.point_grayscale; self._schedule('point', 'grayscale')

    # ========== SPATIAL OPS ==========
    def _render_spatial(self):
        base = self._get_base_for_render()
        if base is None: return
        self._is_busy = True; self._show_loading()
        ms = self.mean_slider.value(); gs = self.gaussian_slider.value()
        sh = self.sharpen_slider.value() / 100.0; edge = self.edge_on
        def task():
            arr = pixmap_to_numpy(base)
            if ms != 3: arr = sf.apply_mean_blur(arr, ms)
            if gs != 3: arr = sf.apply_gaussian_blur(arr, gs)
            if abs(sh - 0.5) > 1e-6:
                sharp = sf.apply_sharpen(arr).astype(np.float64); orig = arr.astype(np.float64)
                arr = np.clip(orig + sh * (sharp - orig), 0, 255).astype(np.uint8)
            if edge: arr = sf.apply_edge_detection(arr)
            return arr
        w = DSPWorker(task, "spatial")
        w.signals.finished.connect(lambda arr: self._on_spatial_render_done(arr, ms, gs, sh, edge))
        w.signals.error.connect(lambda e: (QMessageBox.critical(self, "Error", e), self._hide_loading(), self._set_not_busy()))
        self._workers.append(w); self.threadpool.start(w)

    def _on_spatial_render_done(self, arr, ms, gs, sh, edge):
        self._set_not_busy(); self._hide_loading()
        if arr is None: return
        parts = []
        if ms != 3: parts.append(f"Mean Blur (k={ms})")
        if gs != 3: parts.append(f"Gaussian (k={gs})")
        if abs(sh - 0.5) > 1e-6: parts.append(f"Sharpen ({int(sh*100)}%)")
        if edge: parts.append("Edge Detection")
        self._add_to_short_term(", ".join(parts) if parts else "Spatial", numpy_to_pixmap(arr))
        self.apply_spatial_btn.setEnabled(True); self.apply_spatial_btn.setStyleSheet(self.BTN_APPLY_GREEN)

    def apply_spatial_filter(self):
        if not self.short_term_history and self._has_non_default_spatial_state():
            pm = self.canvas.current_image if self.canvas.current_image is not None else self._get_base_for_render()
            if pm is not None:
                self._add_to_short_term("Spatial", pm)
        if not self.short_term_history:
            self.show_toast("Warning: Adjust a slider first")
            return
        self._commit_short_to_long(); self.reset_spatial()
        self.show_toast("Spatial filter applied successfully")
        self.back_to_menu()

    def create_spatial_page(self):
        p = QWidget(); lay = QVBoxLayout(p); lay.setContentsMargins(16, 16, 16, 16); lay.setSpacing(14)
        lay.addWidget(QLabel("<b style='color:#22c55e;font-size:18px;'>Smoothing & Noise Removal</b>"))
        f = QFormLayout()
        c, self.mean_slider, self.mean_label, self.mean_upd = self.make_slider_row(3, 11, 3, step=2); f.addRow("Mean Blur (k):", c)
        c, self.gaussian_slider, self.gaussian_label, self.gaussian_upd = self.make_slider_row(3, 11, 3, step=2); f.addRow("Gaussian (k):", c)
        lay.addLayout(f); lay.addSpacing(12)
        lay.addWidget(QLabel("<b style='color:#22c55e;font-size:18px;'>Sharpening & Detail Enhancement</b>"))
        sf_ = QFormLayout()
        c, self.sharpen_slider, self.sharpen_label, self.sharpen_upd = self.make_slider_row(0, 100, 50, suffix="%"); sf_.addRow("Strength:", c)
        lay.addLayout(sf_); lay.addSpacing(12)
        bl = QHBoxLayout(); bl.setSpacing(10)
        self.edge_btn = QPushButton("Edge Detection"); self.edge_btn.setCheckable(True); self.edge_btn.setStyleSheet(ACTION_BTN_STYLE); self.edge_btn.clicked.connect(self.toggle_edge); bl.addWidget(self.edge_btn)
        emb = QPushButton("Emboss Effect"); emb.setStyleSheet(ACTION_BTN_STYLE); emb.clicked.connect(lambda: self._show_coming_soon("Emboss Effect")); bl.addWidget(emb)
        lay.addLayout(bl); lay.addSpacing(10)
        nb = QPushButton("Noise Removal (Median Filter)"); nb.setStyleSheet(ACTION_BTN_STYLE); nb.clicked.connect(lambda: self._show_coming_soon("Noise Removal (Median Filter)")); lay.addWidget(nb); lay.addSpacing(12)
        r = QPushButton("Reset"); r.setStyleSheet("background-color:#ef4444;border:1px solid #f87171;border-radius:6px;color:white;font-weight:bold;padding:10px 24px;font-size:15px;")
        r.clicked.connect(self.reset_current_session); lay.addWidget(r)
        self.apply_spatial_btn = QPushButton("Apply Spatial Filter"); self.apply_spatial_btn.setStyleSheet(self.BTN_PRIMARY_STYLE)
        self.apply_spatial_btn.setEnabled(False); self.apply_spatial_btn.clicked.connect(self.apply_spatial_filter); lay.addWidget(self.apply_spatial_btn)
        lay.addStretch()
        for s, k in [(self.mean_slider, 'mean'), (self.gaussian_slider, 'gaussian'), (self.sharpen_slider, 'sharpen')]:
            s.valueChanged.connect(lambda _v, kk=k: self._schedule('spatial', kk))
        return p

    def reset_spatial(self):
        for s in (self.mean_slider, self.gaussian_slider, self.sharpen_slider): s.blockSignals(True)
        self.mean_slider.setValue(3); self.gaussian_slider.setValue(3); self.sharpen_slider.setValue(50)
        self.mean_upd(3); self.gaussian_upd(3); self.sharpen_upd(50)
        for s in (self.mean_slider, self.gaussian_slider, self.sharpen_slider): s.blockSignals(False)
        self.edge_on = False
        if hasattr(self, 'edge_btn'):
            self.edge_btn.setChecked(False)
        self.apply_spatial_btn.setEnabled(False); self.apply_spatial_btn.setStyleSheet(self.BTN_PRIMARY_STYLE)

    def toggle_edge(self):
        self.edge_on = not self.edge_on
        if hasattr(self, 'edge_btn'):
            self.edge_btn.setChecked(self.edge_on)
        self._schedule('spatial', 'edge')

    # ========== FREQUENCY OPS ==========
    def _apply_frequency_filter(self):
        base = self._get_base_for_render()
        if base is None: return
        self._is_busy = True; self._show_loading()
        cutoff = self.freq_cutoff_slider.value()
        kind = self.freq_filter_kind
        order = self.freq_order_spin.value()
        filter_type = self.freq_filter_type
        
        def task():
            arr = pixmap_to_numpy(base)
            if filter_type == 'low':
                result = fd.apply_low_pass(arr, cutoff, kind=kind, order=order)
            else:
                result = fd.apply_high_pass(arr, cutoff, kind=kind, order=order)
            return result
        
        w = DSPWorker(task, "frequency")
        w.signals.finished.connect(lambda arr: self._on_freq_render_done(arr, filter_type, kind, cutoff, order))
        w.signals.error.connect(lambda e: (QMessageBox.critical(self, "Error", str(e)), self._hide_loading(), self._set_not_busy()))
        self._workers.append(w); self.threadpool.start(w)

    def _on_freq_render_done(self, arr, filter_type, kind, cutoff, order):
        self._set_not_busy(); self._hide_loading()
        if arr is None: return
        type_name = "Low Pass" if filter_type == 'low' else "High Pass"
        name = f"{type_name} ({kind.capitalize()}, cutoff={cutoff}"
        if kind == 'butterworth':
            name += f", order={order}"
        name += ")"
        self._add_to_short_term(name, numpy_to_pixmap(arr))
        self.apply_freq_btn.setEnabled(True); self.apply_freq_btn.setStyleSheet(self.BTN_APPLY_GREEN)

    def apply_frequency_filter(self):
        if self.original_pixmap is None:
            self.show_toast("Warning: Open an image first")
            return
        self._apply_frequency_filter()

    def commit_frequency_filter(self):
        if not self.short_term_history or self.current_operation_type != 'frequency':
            self.show_toast("Warning: Apply a filter first")
            return
        self._commit_short_to_long()
        self.reset_frequency()
        self.show_toast("Frequency filter applied successfully")
        self.back_to_menu()

    def show_magnitude_spectrum(self):
        if self.original_pixmap is None:
            self.show_toast("Warning: Open an image first")
            return
        self._is_busy = True; self._show_loading()
        base = self._get_base_for_render()
        if base is None:
            self._hide_loading(); self._set_not_busy(); return
        
        def task():
            arr = pixmap_to_numpy(base)
            spectrum = fd.magnitude_spectrum(arr)
            return spectrum
        
        w = DSPWorker(task, "spectrum")
        w.signals.finished.connect(self._on_spectrum_done)
        w.signals.error.connect(lambda e: (QMessageBox.critical(self, "Error", str(e)), self._hide_loading(), self._set_not_busy()))
        self._workers.append(w); self.threadpool.start(w)

    def _on_spectrum_done(self, spectrum):
        self._set_not_busy(); self._hide_loading()
        if spectrum is None: return
        pm = numpy_to_pixmap(spectrum)
        self.spectrum_viewer = SpectrumViewerWindow(pm, "Magnitude Spectrum", self)
        self.spectrum_viewer.exec()

    def create_frequency_page(self):
        p = QWidget(); lay = QVBoxLayout(p); lay.setContentsMargins(16, 16, 16, 16); lay.setSpacing(16)
        
        lay.addWidget(QLabel("<b style='color:#22c55e;font-size:18px;'>Filter Type</b>"))
        type_row = QHBoxLayout()
        self.freq_low_btn = QPushButton("Low Pass"); self.freq_low_btn.setCheckable(True); self.freq_low_btn.setChecked(True)
        self.freq_low_btn.setStyleSheet(TOGGLE_BTN_STYLE); self.freq_low_btn.clicked.connect(lambda: self._set_freq_type('low'))
        self.freq_high_btn = QPushButton("High Pass"); self.freq_high_btn.setCheckable(True)
        self.freq_high_btn.setStyleSheet(TOGGLE_BTN_STYLE); self.freq_high_btn.clicked.connect(lambda: self._set_freq_type('high'))
        type_row.addWidget(self.freq_low_btn); type_row.addWidget(self.freq_high_btn)
        lay.addLayout(type_row); lay.addSpacing(16)
        
        lay.addWidget(QLabel("<b style='color:#22c55e;font-size:18px;'>Filter Kind</b>"))
        kind_row = QHBoxLayout()
        self.freq_gaussian_btn = QPushButton("Gaussian"); self.freq_gaussian_btn.setCheckable(True); self.freq_gaussian_btn.setChecked(True)
        self.freq_gaussian_btn.setStyleSheet(TOGGLE_BTN_STYLE); self.freq_gaussian_btn.clicked.connect(lambda: self._set_freq_kind('gaussian'))
        self.freq_butterworth_btn = QPushButton("Butterworth"); self.freq_butterworth_btn.setCheckable(True)
        self.freq_butterworth_btn.setStyleSheet(TOGGLE_BTN_STYLE); self.freq_butterworth_btn.clicked.connect(lambda: self._set_freq_kind('butterworth'))
        self.freq_ideal_btn = QPushButton("Ideal"); self.freq_ideal_btn.setCheckable(True)
        self.freq_ideal_btn.setStyleSheet(TOGGLE_BTN_STYLE); self.freq_ideal_btn.clicked.connect(lambda: self._set_freq_kind('ideal'))
        kind_row.addWidget(self.freq_gaussian_btn); kind_row.addWidget(self.freq_butterworth_btn); kind_row.addWidget(self.freq_ideal_btn)
        lay.addLayout(kind_row); lay.addSpacing(16)
        
        lay.addWidget(QLabel("<b style='color:#22c55e;font-size:18px;'>Parameters</b>"))
        f = QFormLayout()
        c, self.freq_cutoff_slider, self.freq_cutoff_label, self.freq_cutoff_upd = self.make_slider_row(10, 200, 50); f.addRow("Cutoff Radius:", c)
        lay.addLayout(f); lay.addSpacing(8)
        
        self.freq_order_row = QWidget()
        of = QFormLayout(self.freq_order_row); of.setContentsMargins(0, 0, 0, 0)
        self.freq_order_spin = QSpinBox(); self.freq_order_spin.setRange(1, 10); self.freq_order_spin.setValue(2)
        of.addRow("Order (Butterworth):", self.freq_order_spin)
        lay.addWidget(self.freq_order_row)
        self._update_freq_order_visibility()
        lay.addSpacing(16)
        
        bl = QHBoxLayout()
        spec_btn = QPushButton("Show Spectrum"); spec_btn.setStyleSheet(ACTION_BTN_STYLE); spec_btn.clicked.connect(self.show_magnitude_spectrum); bl.addWidget(spec_btn)
        lay.addLayout(bl); lay.addSpacing(16)
        
        r = QPushButton("Reset"); r.setStyleSheet("background-color:#ef4444;border:1px solid #f87171;border-radius:6px;color:white;font-weight:bold;padding:10px 24px;font-size:15px;")
        r.clicked.connect(self.reset_current_session); lay.addWidget(r)
        self.apply_freq_btn = QPushButton("Apply Frequency Filter"); self.apply_freq_btn.setStyleSheet(self.BTN_PRIMARY_STYLE)
        self.apply_freq_btn.setEnabled(False); self.apply_freq_btn.clicked.connect(self.commit_frequency_filter); lay.addWidget(self.apply_freq_btn)
        lay.addStretch()
        return p

    def _set_freq_type(self, t):
        self.freq_filter_type = t
        self.freq_low_btn.setChecked(t == 'low')
        self.freq_high_btn.setChecked(t == 'high')

    def _set_freq_kind(self, k):
        self.freq_filter_kind = k
        self.freq_gaussian_btn.setChecked(k == 'gaussian')
        self.freq_butterworth_btn.setChecked(k == 'butterworth')
        self.freq_ideal_btn.setChecked(k == 'ideal')
        self._update_freq_order_visibility()

    def reset_frequency(self):
        self.freq_cutoff_slider.blockSignals(True); self.freq_order_spin.blockSignals(True)
        self.freq_cutoff_slider.setValue(50); self.freq_cutoff_upd(50)
        self.freq_order_spin.setValue(2)
        self.freq_cutoff_slider.blockSignals(False); self.freq_order_spin.blockSignals(False)
        self.freq_filter_type = 'low'; self.freq_filter_kind = 'gaussian'; self.freq_order = 2
        self.freq_low_btn.setChecked(True); self.freq_high_btn.setChecked(False)
        self.freq_gaussian_btn.setChecked(True); self.freq_butterworth_btn.setChecked(False); self.freq_ideal_btn.setChecked(False)
        self._update_freq_order_visibility()
        self.apply_freq_btn.setEnabled(False); self.apply_freq_btn.setStyleSheet(self.BTN_PRIMARY_STYLE)

    # ========== HISTOGRAM OPS ==========
    def create_histogram_page(self):
        p = QWidget(); lay = QVBoxLayout(p); lay.setContentsMargins(16, 16, 16, 16); lay.setSpacing(16)
        lay.addWidget(QLabel("<b style='color:#22c55e;font-size:18px;'>Histogram Visualization</b>"))
        sh = QPushButton("Show Histogram"); sh.setStyleSheet(ACTION_BTN_STYLE); sh.clicked.connect(lambda: self._show_coming_soon("Histogram Visualization")); lay.addWidget(sh); lay.addSpacing(16)
        lay.addWidget(QLabel("<b style='color:#22c55e;font-size:18px;'>Histogram Equalization</b>"))
        eq = QPushButton("Equalize Histogram"); eq.setStyleSheet(ACTION_BTN_STYLE); eq.clicked.connect(lambda: self._show_coming_soon("Histogram Equalization")); lay.addWidget(eq); lay.addSpacing(16)
        lay.addWidget(QLabel("<b style='color:#22c55e;font-size:18px;'>Contrast Stretch</b>"))
        self.min_thresh_slider = QSlider(Qt.Orientation.Horizontal); self.min_thresh_slider.setRange(0, 255); self.min_thresh_slider.setValue(0); self.min_thresh_slider.setStyleSheet(SLIDER_STYLE)
        self.max_thresh_slider = QSlider(Qt.Orientation.Horizontal); self.max_thresh_slider.setRange(0, 255); self.max_thresh_slider.setValue(255); self.max_thresh_slider.setStyleSheet(SLIDER_STYLE)
        self.min_val_label = QLabel("0"); self.min_val_label.setStyleSheet("color:#22c55e;font-weight:bold;font-size:16px;"); self.min_val_label.setMinimumWidth(40); self.min_val_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.max_val_label = QLabel("255"); self.max_val_label.setStyleSheet("color:#22c55e;font-weight:bold;font-size:16px;"); self.max_val_label.setMinimumWidth(40); self.max_val_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        def on_min(v):
            self.min_val_label.setText(str(v))
            if v > self.max_thresh_slider.value(): self.max_thresh_slider.blockSignals(True); self.max_thresh_slider.setValue(v); self.max_val_label.setText(str(v)); self.max_thresh_slider.blockSignals(False)
        def on_max(v):
            self.max_val_label.setText(str(v))
            if v < self.min_thresh_slider.value(): self.min_thresh_slider.blockSignals(True); self.min_thresh_slider.setValue(v); self.min_val_label.setText(str(v)); self.min_thresh_slider.blockSignals(False)
        self.min_thresh_slider.valueChanged.connect(on_min); self.max_thresh_slider.valueChanged.connect(on_max)
        mr = QHBoxLayout(); mr.addWidget(QLabel("Min Threshold:")); mr.addWidget(self.min_thresh_slider); mr.addWidget(self.min_val_label); lay.addLayout(mr)
        xr = QHBoxLayout(); xr.addWidget(QLabel("Max Threshold:")); xr.addWidget(self.max_thresh_slider); xr.addWidget(self.max_val_label); lay.addLayout(xr)
        r = QPushButton("Reset"); r.setStyleSheet("background-color:#ef4444;border:1px solid #f87171;border-radius:6px;color:white;font-weight:bold;padding:10px 24px;font-size:15px;")
        r.clicked.connect(self.reset_current_session); lay.addWidget(r)
        b = QPushButton("Apply Stretch"); b.setStyleSheet(self.BTN_PRIMARY_STYLE); b.clicked.connect(lambda: self._show_coming_soon("Contrast Stretch")); lay.addWidget(b); lay.addStretch(); return p
    def reset_histogram(self):
        self.min_thresh_slider.blockSignals(True); self.max_thresh_slider.blockSignals(True)
        self.min_thresh_slider.setValue(0); self.max_thresh_slider.setValue(255)
        self.min_val_label.setText("0"); self.max_val_label.setText("255")
        self.min_thresh_slider.blockSignals(False); self.max_thresh_slider.blockSignals(False)

    # ========== GEOMETRIC OPS ==========
    def create_geometric_page(self):
        p = QWidget(); lay = QVBoxLayout(p); lay.setContentsMargins(14, 10, 14, 10); lay.setSpacing(6)
        hdr_style = "color:#22c55e;font-size:15px;font-weight:bold;"
        spin_style = "padding:4px 6px;font-size:13px;"

        lay.addWidget(QLabel(f"<span style='{hdr_style}'>Interpolation Method</span>"))
        ip = QComboBox(); ip.addItems(["Nearest Neighbor", "Bilinear", "Bicubic"])
        ip.setStyleSheet("padding:5px 10px;font-size:13px;")
        lay.addWidget(ip); lay.addSpacing(4)

        lay.addWidget(QLabel(f"<span style='{hdr_style}'>Rotation</span>"))
        rf = QFormLayout(); rf.setVerticalSpacing(4); rf.setContentsMargins(0, 0, 0, 0)
        self.rot_spin = QSpinBox(); self.rot_spin.setRange(-360, 360); self.rot_spin.setSuffix(" deg"); self.rot_spin.setValue(0)
        self.rot_spin.setStyleSheet(spin_style)
        rf.addRow("Angle:", self.rot_spin); lay.addLayout(rf); lay.addSpacing(4)

        lay.addWidget(QLabel(f"<span style='{hdr_style}'>Scaling</span>"))
        sff = QFormLayout(); sff.setVerticalSpacing(4); sff.setContentsMargins(0, 0, 0, 0)
        self.scale_spin = QDoubleSpinBox(); self.scale_spin.setRange(0.1, 5.0); self.scale_spin.setSingleStep(0.1); self.scale_spin.setValue(1.0)
        self.scale_spin.setStyleSheet(spin_style)
        sff.addRow("Factor:", self.scale_spin); lay.addLayout(sff); lay.addSpacing(4)

        lay.addWidget(QLabel(f"<span style='{hdr_style}'>Translation</span>"))
        tf = QFormLayout(); tf.setVerticalSpacing(4); tf.setContentsMargins(0, 0, 0, 0)
        self.x_spin = QSpinBox(); self.x_spin.setRange(-500, 500); self.x_spin.setSuffix(" px"); self.x_spin.setStyleSheet(spin_style)
        self.y_spin = QSpinBox(); self.y_spin.setRange(-500, 500); self.y_spin.setSuffix(" px"); self.y_spin.setStyleSheet(spin_style)
        tf.addRow("X Offset:", self.x_spin)
        tf.addRow("Y Offset:", self.y_spin); lay.addLayout(tf); lay.addSpacing(6)

        r = QPushButton("Reset")
        r.setStyleSheet("background-color:#ef4444;border:1px solid #f87171;border-radius:6px;color:white;font-weight:bold;padding:8px 18px;font-size:14px;")
        r.clicked.connect(self.reset_current_session); lay.addWidget(r)

        b = QPushButton("Apply Transformation")
        b.setStyleSheet("background-color:#2563eb;border:1px solid #3b82f6;border-radius:6px;color:white;font-weight:bold;padding:8px 18px;font-size:14px;")
        b.clicked.connect(lambda: self._show_coming_soon("Geometric Transformations")); lay.addWidget(b)
        lay.addStretch(); return p

    def reset_geometric(self):
        self.rot_spin.setValue(0); self.scale_spin.setValue(1.0); self.x_spin.setValue(0); self.y_spin.setValue(0)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo.png")
    if os.path.exists(logo_path):
        app.setWindowIcon(QIcon(logo_path))
    window = MainWindow()
    window.showMaximized()
    sys.exit(app.exec())
