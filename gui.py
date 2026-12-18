import sys
import os
import time
import numpy as np
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                               QPushButton, QLabel, QSlider, QComboBox, QStackedWidget,
                               QFormLayout, QSpinBox, QDoubleSpinBox, QSplitter, QFrame,
                               QSizePolicy, QDialog, QFileDialog, QMessageBox, QScrollArea,
                               QProgressBar, QCheckBox, QListWidget, QAbstractButton)
from PySide6.QtCore import (Qt, QTimer, Signal, QRunnable, QObject, QThreadPool, QSize, QEvent, QRect, QPoint,
                             QPointF, QRectF, QMarginsF, QUrl)
from PySide6.QtGui import (QPixmap, QImage, QIcon, QAction, QKeySequence, QFont, QColor, QPainter, QPen,
                           QPainterPath, QFontMetricsF, QPdfWriter, QPageSize, QPageLayout)
import spatialFiltering as sf
import point_operations as po
import frequency_domain as fd
import histogram_processing as hp
import geometric_transformations as gt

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
    font-weight: 600;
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
    padding: 8px 7px;
    color: #f8fafc;
    font-size: 14px;
    font-weight: 600;
}
QPushButton:hover { background-color: #334155; border-color: #64748b; }
QPushButton:pressed { background-color: #475569; }
QPushButton:checked {
    background-color: #2563eb;
    border-color: #3b82f6;
    color: white;
    font-weight: 600;
}
"""
HISTORY_LIST_STYLE = """
QListWidget { background-color: transparent; border: none; color: #cbd5e1; font-size: 13px; outline: none; }
QListWidget::item { padding: 8px 10px; border-radius: 6px; margin-bottom: 2px; }
QListWidget::item:hover { background-color: #1e293b; }
QListWidget::item:selected { background-color: #1d4ed8; color: #ffffff; font-weight: bold; }
"""
def readable_step_name(name):
    for prefix in ("Point", "Spatial", "Frequency", "Histogram", "Geometric", "Operation"):
        head = prefix + " ("
        if name.startswith(head) and name.endswith(")"): return name[len(head):-1]
    return name
DISCARD_DIALOG_STYLE = """
QMessageBox { background-color: #1e293b; }
QMessageBox QLabel { color: #e2e8f0; background: transparent; font-size: 15px; }
QMessageBox QPushButton {
    background-color: #334155; border: 1px solid #64748b; color: #f8fafc;
    font-weight: bold; padding: 10px 22px; border-radius: 6px; font-size: 14px; min-width: 120px;
}
QMessageBox QPushButton:hover { background-color: #475569; }
QMessageBox QPushButton:default { border: 2px solid #94a3b8; }
"""
SECTION_ICONS = {
    "Point Operations": ("point", "#38bdf8"),
    "Spatial Filtering": ("spatial", "#4ade80"),
    "Frequency-Domain": ("frequency", "#c4b5fd"),
    "Histogram Processing": ("histogram", "#fbbf24"),
    "Geometric Transformations": ("geometric", "#fda4af"),
}
def draw_section_glyph(p, kind, color):
    c = QColor(color)
    pen = QPen(c); pen.setWidthF(2.0)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap); pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    p.setPen(pen); p.setBrush(Qt.BrushStyle.NoBrush)
    if kind == "point":
        rails = ((6.0, 8.5), (12.0, 15.5), (18.0, 11.0))
        for y, _ in rails: p.drawLine(QPointF(3.2, y), QPointF(20.8, y))
        p.setPen(QPen(Qt.PenStyle.NoPen)); p.setBrush(c)
        for y, x in rails: p.drawEllipse(QPointF(x, y), 2.7, 2.7)
    elif kind == "spatial":
        cells = ((2.8, 2.8), (9.5, 2.8), (16.2, 2.8), (2.8, 9.5), (9.5, 9.5), (16.2, 9.5),
                 (2.8, 16.2), (9.5, 16.2), (16.2, 16.2))
        p.setPen(QPen(Qt.PenStyle.NoPen)); p.setBrush(c)
        for x, y in cells:
            p.drawRoundedRect(QRectF(x, y, 5.0, 5.0), 1.4, 1.4)
        p.setBrush(Qt.BrushStyle.NoBrush); p.setPen(pen)
        p.drawRoundedRect(QRectF(9.5, 9.5, 5.0, 5.0), 1.4, 1.4)
    elif kind == "frequency":
        path = QPainterPath(); path.moveTo(2.6, 13.0)
        path.cubicTo(5.2, 3.4, 8.2, 3.4, 10.8, 12.2)
        path.cubicTo(13.2, 20.4, 17.2, 19.4, 21.4, 8.2)
        p.drawPath(path)
        p.setPen(QPen(Qt.PenStyle.NoPen)); p.setBrush(c)
        p.drawEllipse(QPointF(21.4, 8.2), 2.3, 2.3)
    elif kind == "histogram":
        bars = ((3.0, 12.0), (7.8, 7.0), (12.6, 3.6), (17.4, 9.4))
        p.setPen(QPen(Qt.PenStyle.NoPen)); p.setBrush(c)
        for x, top in bars:
            p.drawRoundedRect(QRectF(x, top, 3.6, 20.6 - top), 1.3, 1.3)
        p.setPen(pen); p.drawLine(QPointF(2.6, 21.2), QPointF(21.4, 21.2))
    elif kind == "geometric":
        p.drawRoundedRect(QRectF(2.2, 8.3, 5.6, 5.6), 1.2, 1.2)
        p.save(); p.translate(18.9, 11.1); p.rotate(45)
        p.drawRoundedRect(QRectF(-3.0, -3.0, 6.0, 6.0), 1.2, 1.2); p.restore()
        p.setPen(pen); p.drawLine(QPointF(8.6, 11.1), QPointF(13.9, 11.1))
        p.drawLine(QPointF(13.9, 11.1), QPointF(12.1, 9.4)); p.drawLine(QPointF(13.9, 11.1), QPointF(12.1, 12.8))
ICON_CACHE = {}
def make_section_icon(kind, color, size=24, disabled="#64748b"):
    key = ("section", kind, color, disabled, size)
    if key in ICON_CACHE: return ICON_CACHE[key]
    icon = QIcon()
    for c, mode in ((color, QIcon.Mode.Normal), (disabled, QIcon.Mode.Disabled)):
        for scale in (1, 2):
            pm = QPixmap(size * scale, size * scale); pm.setDevicePixelRatio(scale)
            pm.fill(Qt.GlobalColor.transparent)
            painter = QPainter(pm)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            painter.scale(size / 24.0, size / 24.0)
            draw_section_glyph(painter, kind, c)
            painter.end()
            icon.addPixmap(pm, mode, QIcon.State.Off)
    ICON_CACHE[key] = icon
    return icon
def split_step_name(name):
    if name.endswith(")") and " (" in name:
        head, rest = name.split(" (", 1)
        return head, rest[:-1]
    return name, ""
def write_session_report(path, image_name, steps, final_pixmap, when):
    writer = QPdfWriter(path)
    writer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
    writer.setResolution(150)
    writer.setPageMargins(QMarginsF(0, 0, 0, 0))
    writer.setTitle("Image Processing Report")
    painter = QPainter()
    if not painter.begin(writer): return False
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
    W = writer.width(); H = writer.height()
    margin = 70; cw = W - 2 * margin
    page = [1]; cursor = [margin]
    def style(size, color, bold=False):
        f = QFont("Helvetica"); f.setPointSizeF(size); f.setBold(bold)
        painter.setFont(f); painter.setPen(QPen(QColor(color)))
        return QFontMetricsF(f, writer)
    def footer():
        style(8.5, "#94a3b8")
        painter.drawText(QRectF(margin, H - 48, cw, 26), Qt.AlignmentFlag.AlignRight, f"Page {page[0]}")
    def new_page():
        footer(); writer.newPage(); page[0] += 1; cursor[0] = margin
    def space(h):
        if cursor[0] + h > H - margin: new_page()
    def text_line(s, size, color, bold=False, gap=8, wrap=None):
        fm = style(size, color, bold)
        height = fm.height() if wrap is None else wrap
        space(height)
        rect = QRectF(margin, cursor[0], cw, height)
        flags = int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        if wrap is not None: flags |= int(Qt.TextFlag.TextWordWrap)
        painter.drawText(rect, flags, s)
        cursor[0] += height + gap
    def rule(gap=14):
        space(2)
        painter.setPen(QPen(QColor("#cbd5e1"), 1))
        painter.drawLine(QPointF(margin, cursor[0]), QPointF(margin + cw, cursor[0]))
        cursor[0] += gap
    def picture_height(pm, w, hmax):
        if pm is None or pm.isNull(): return 0
        sc = min(w / float(pm.width()), hmax / float(pm.height()))
        return 24 + pm.height() * sc
    def draw_picture(pm, x, y, w, hmax, caption):
        if pm is None or pm.isNull(): return
        style(8.5, "#64748b")
        painter.drawText(QRectF(x, y, w, 20), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, caption)
        sc = min(w / float(pm.width()), hmax / float(pm.height()))
        dw, dh = pm.width() * sc, pm.height() * sc
        box = QRectF(x, y + 24, dw, dh)
        painter.setPen(QPen(QColor("#cbd5e1"), 1)); painter.drawRect(box)
        painter.drawPixmap(box, pm, QRectF(0, 0, pm.width(), pm.height()))
    text_line("Image Processing Report", 20, "#0f172a", bold=True, gap=6)
    text_line(f"Image: {image_name}", 11.5, "#1e293b", gap=3)
    text_line(f"Date: {when}", 10, "#475569", gap=3)
    text_line(f"Steps applied: {len(steps)}", 10, "#475569", gap=6)
    rule(20)
    for index, (name, before, after) in enumerate(steps, 1):
        head, params = split_step_name(name)
        space(60)
        text_line(f"Step {index}: {head}", 13, "#0f172a", bold=True, gap=3)
        if params: text_line(params, 10, "#475569", gap=10)
        else: cursor[0] += 6
        gapw = 26; half = (cw - gapw) / 2.0; hmax = 330
        row_h = max(picture_height(before, half, hmax), picture_height(after, half, hmax))
        space(row_h + 16)
        y0 = cursor[0]
        draw_picture(before, margin, y0, half, hmax, "Before")
        draw_picture(after, margin + half + gapw, y0, half, hmax, "After")
        cursor[0] = y0 + row_h + 24
        rule(22)
    space(50)
    if final_pixmap is not None and not final_pixmap.isNull():
        space(40 + 200)
        text_line("Final Result", 13, "#0f172a", bold=True, gap=8)
        avail = H - margin - cursor[0] - 16
        sc = min(cw / float(final_pixmap.width()), avail / float(final_pixmap.height()))
        dw, dh = final_pixmap.width() * sc, final_pixmap.height() * sc
        box = QRectF(margin, cursor[0], dw, dh)
        painter.setPen(QPen(QColor("#cbd5e1"), 1)); painter.drawRect(box)
        painter.drawPixmap(box, final_pixmap, QRectF(0, 0, final_pixmap.width(), final_pixmap.height()))
        cursor[0] += dh + 12
    footer()
    painter.end()
    return True
SOUND_EVENTS = {
    "startup": "snd-1.mp3",
    "exit": "snd-2.mp3",
    "discard": "snd-3.mp3",
    "clean": "snd-4.mp3",
    "curtain": "snd-4.mp3",
    "export": "snd-5.mp3",
    "warn": "snd-6.mp3",
    "busy": "snd-7.mp3",
    "click": "click.wav",
}
SOUND_VOLUME = 0.35
EVENT_VOLUME = {"click": 0.6}
RESET_BTN_STYLE = "QPushButton{background-color:#ef4444;border:1px solid #f87171;border-radius:6px;color:white;font-weight:bold;padding:8px 9px;font-size:14px;}QPushButton:disabled{background-color:#7f1d1d;border:1px solid #b91c1c;color:#fecaca;}"
APPLY_BTN_STYLE = "QPushButton{background-color:#2563eb;border:1px solid #3b82f6;border-radius:6px;color:white;font-weight:bold;padding:8px 9px;font-size:14px;}QPushButton:disabled{background-color:#1e3a8a;border:1px solid #3b82f6;color:#cbd5e1;}"
GROUP_STYLE = """
QFrame#settingsGroup {
    background-color: #16202f;
    border: 1px solid #334155;
    border-radius: 8px;
}
"""
TOOLTIP_STYLE = """
QToolTip { background-color: #0f172a; color: #e2e8f0; border: 1px solid #475569; padding: 6px 10px; font-size: 13px; }
"""
def asset_path(*parts):
    base = getattr(sys, "_MEIPASS", None)
    if not base: base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, *parts)
class SoundBoard(QObject):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._players = {}; self._outputs = {}
        try:
            from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput
            self._player_class = QMediaPlayer; self._output_class = QAudioOutput
        except Exception:
            self._player_class = None; self._output_class = None
    def available(self):
        return self._player_class is not None
    def stop(self, event):
        player = self._players.get(event)
        if player is None: return
        try:
            player.stop()
        except Exception:
            pass
    def play(self, event, restart=False):
        if self._player_class is None: return None
        name = SOUND_EVENTS.get(event)
        if not name: return None
        path = asset_path("sounds", name)
        if not os.path.isfile(path): return None
        try:
            player = self._players.get(event)
            if player is None:
                output = self._output_class(self)
                output.setVolume(EVENT_VOLUME.get(event, SOUND_VOLUME))
                player = self._player_class(self)
                player.setAudioOutput(output)
                self._players[event] = player; self._outputs[event] = output
            for other_event, other in self._players.items():
                if other is not player and other.source().toLocalFile() == path and other.playbackState() != other.PlaybackState.StoppedState:
                    other.stop()
            same = player.source().toLocalFile() == path
            if not restart and same and player.playbackState() != player.PlaybackState.StoppedState:
                return player
            if not same:
                player.setSource(QUrl.fromLocalFile(path))
            elif player.playbackState() != player.PlaybackState.StoppedState:
                player.setPosition(0)
            player.play()
            return player
        except Exception:
            return None
    def preload(self, event):
        if self._player_class is None: return
        name = SOUND_EVENTS.get(event)
        if not name: return
        path = asset_path("sounds", name)
        if not os.path.isfile(path): return
        try:
            player = self._players.get(event)
            if player is None:
                output = self._output_class(self)
                output.setVolume(EVENT_VOLUME.get(event, SOUND_VOLUME))
                player = self._player_class(self)
                player.setAudioOutput(output)
                self._players[event] = player; self._outputs[event] = output
            if player.source().toLocalFile() != path:
                player.setSource(QUrl.fromLocalFile(path))
        except Exception:
            pass
# --- WORKER ---
class WorkerSignals(QObject):
    finished = Signal(object)
    error = Signal(str)
    timed = Signal(float)
class DSPWorker(QRunnable):
    def __init__(self, func, name, *args, **kwargs):
        super().__init__()
        self.func = func; self.name = name; self.args = args; self.kwargs = kwargs
        self.signals = WorkerSignals()
    def run(self):
        started = time.perf_counter()
        try:
            result = self.func(*self.args, **self.kwargs)
        except Exception as e:
            self.signals.error.emit(str(e)); return
        self.signals.timed.emit((time.perf_counter() - started) * 1000.0)
        self.signals.finished.emit(result)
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
IMAGE_EXTENSIONS = ('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.tiff', '.webp')
def image_path_from_mime(mime):
    if not mime.hasUrls(): return None
    for url in mime.urls():
        if url.isLocalFile():
            fp = url.toLocalFile()
            if os.path.splitext(fp)[1].lower() in IMAGE_EXTENSIONS: return fp
    return None
def spectrum_stretch(values):
    low = float(np.percentile(values, 1.0)); high = float(np.percentile(values, 99.5))
    if high <= low: return np.zeros(values.shape, dtype=np.uint8)
    return np.clip((values - low) / (high - low) * 255.0, 0, 255).astype(np.uint8)
def magnitude_spectrum_views(image):
    values = np.asarray(image, dtype=np.float32)
    if values.ndim == 3: values = 0.299 * values[:, :, 0] + 0.587 * values[:, :, 1] + 0.114 * values[:, :, 2]
    padded = fd.pad_to_shape(values, fd.frequency_shape(values)).astype(np.float32)
    magnitude = np.abs(fd.fftshift(fd.fft_2d(padded)))
    return spectrum_stretch(magnitude), spectrum_stretch(np.log1p(magnitude))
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
# --- SPECTRUM VIEWER WINDOW ---
class SpectrumViewerWindow(QDialog):
    def __init__(self, linear_pixmap, log_pixmap, title="Magnitude Spectrum", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title); self.setStyleSheet(DARK_THEME)
        self.setWindowState(Qt.WindowState.WindowMaximized); self.resize(1400, 900)
        self.linear_pixmap = linear_pixmap; self.log_pixmap = log_pixmap
        layout = QVBoxLayout(self); layout.setContentsMargins(20, 20, 20, 20)
        hl = QHBoxLayout()
        tl = QLabel(f"<h2 style='font-size: 22px;'>{title}</h2>")
        tl.setStyleSheet("color:#22c55e;border:none;background:transparent;")
        hl.addWidget(tl); hl.addStretch()
        self.mode_label = QLabel()
        self.mode_label.setStyleSheet("color:#94a3b8;font-size:15px;border:none;background:transparent;")
        hl.addWidget(self.mode_label); hl.addSpacing(14)
        self.log_check = QCheckBox("Log scale"); self.log_check.setChecked(True)
        self.log_check.setStyleSheet("QCheckBox{color:#f8fafc;font-size:15px;border:none;background:transparent;}QCheckBox::indicator{width:16px;height:16px;}")
        self.log_check.toggled.connect(self.set_log_scale); hl.addWidget(self.log_check)
        layout.addLayout(hl)
        self.image_display = QLabel(); self.image_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_display.setStyleSheet("background-color:#1e293b;border:1px solid #334155;border-radius:8px;")
        self.image_display.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout.addWidget(self.image_display, stretch=1)
        self.set_log_scale(True)
        self.save_status = QLabel("")
        self.save_status.setStyleSheet("color:#22c55e;font-size:14px;border:none;background:transparent;")
        layout.addWidget(self.save_status, 0, Qt.AlignmentFlag.AlignHCenter)
        bc = QWidget(); bl = QHBoxLayout(bc); bl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sb = QPushButton("Save PNG"); sb.setStyleSheet("background-color:#2563eb;border:1px solid #3b82f6;color:white;font-weight:bold;font-size:15px;padding:10px 32px;border-radius:6px;")
        sb.setToolTip("Save the spectrum shown here as a PNG")
        sb.clicked.connect(self.save_png); bl.addWidget(sb); bl.addSpacing(12)
        cb = QPushButton("Close"); cb.setStyleSheet("background-color:#334155;border:1px solid #475569;color:white;font-weight:bold;font-size:15px;padding:10px 32px;border-radius:6px;")
        cb.clicked.connect(self.accept); bl.addWidget(cb); layout.addWidget(bc)
    def save_png(self):
        pixmap = self.log_pixmap if self.log_check.isChecked() else self.linear_pixmap
        if pixmap is None or pixmap.isNull():
            self.save_status.setText("Nothing to save"); return
        fp, _ = QFileDialog.getSaveFileName(self, "Save Spectrum", "spectrum.png", "PNG (*.png)")
        if not fp: return
        if not fp.lower().endswith(".png"): fp += ".png"
        if pixmap.save(fp): self.save_status.setText(f"Saved: {os.path.basename(fp)}")
        else: self.save_status.setText("Could not save the image")
    def set_log_scale(self, on):
        self.mode_label.setText("log(1 + |F|)" if on else "|F|")
        pixmap = self.log_pixmap if on else self.linear_pixmap
        if pixmap and not pixmap.isNull():
            self.image_display.setPixmap(pixmap.scaled(1200, 800, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        else: self.image_display.clear()
# --- CANVAS ---
EMPTY_CANVAS_TEXT = "Double-click to open an image"
PANE_STYLE = "border:1px solid #334155;background:#0f172a;border-radius:6px;"
PANE_STYLE_ACTIVE = "border:2px dashed #22c55e;background:#0f172a;border-radius:6px;"
class PaneScrollArea(QScrollArea):
    fit_inset = (2, 2)
    def sizeHint(self):
        w = self.widget()
        if w is None or self.widgetResizable(): return super().sizeHint()
        return QSize(w.width() + self.fit_inset[0], w.height() + self.fit_inset[1])
class CanvasPane(QWidget):
    def __init__(self, title, accent, on_open, on_drop, parent=None):
        super().__init__(parent)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setAcceptDrops(True)
        self.pixmap = None; self.on_open = on_open; self.on_drop = on_drop
        self.title_label = QLabel(title)
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setStyleSheet(f"color:{accent};font-size:13px;font-weight:600;border:none;background:transparent;")
        self.image_label = QLabel(EMPTY_CANVAS_TEXT)
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setStyleSheet("color:#94a3b8;font-size:15px;font-weight:500;border:none;background:transparent;")
        self.image_label.setWordWrap(True)
        self._inset = (2, 2)
        self.scroll_area = PaneScrollArea(); self.scroll_area.setWidget(self.image_label); self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet(PANE_STYLE); self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        lay = QVBoxLayout(self); lay.setContentsMargins(0, 0, 0, 0); lay.setSpacing(6)
        lay.addWidget(self.title_label)
        lay.addWidget(self.scroll_area, stretch=1, alignment=Qt.AlignmentFlag.AlignHCenter)
        self._drag_from = None; self._drag_bars = (0, 0); self.on_zoom = None
        self.image_label.installEventFilter(self); self.scroll_area.viewport().installEventFilter(self)
    def set_title(self, text, color):
        self.title_label.setText(text)
        self.title_label.setStyleSheet(f"color:{color};font-size:13px;font-weight:600;border:none;background:transparent;")
    def set_pixmap(self, pixmap):
        self.pixmap = pixmap
        self.image_label.setText(EMPTY_CANVAS_TEXT if pixmap is None else "")
    def render(self, factor, resizable):
        if self.pixmap is None: return
        w = max(1, int(self.pixmap.width() * factor)); h = max(1, int(self.pixmap.height() * factor))
        s = self.pixmap.scaled(w, h, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        self.image_label.setPixmap(s)
        if resizable or (s.width() <= self.scroll_area.viewport().width() and s.height() <= self.scroll_area.viewport().height()):
            self.image_label.setMinimumSize(0, 0); self.image_label.setMaximumSize(16777215, 16777215)
            self.scroll_area.setWidgetResizable(True)
        else:
            self.scroll_area.setWidgetResizable(False); self.image_label.setFixedSize(s.size())
    def chrome(self):
        sa = self.scroll_area
        ix = sa.width() - sa.viewport().width(); iy = sa.height() - sa.viewport().height()
        if ix > 0 and iy > 0: self._inset = (min(self._inset[0], ix), min(self._inset[1], iy))
        return self._inset
    def expand(self):
        self.layout().setAlignment(self.scroll_area, Qt.AlignmentFlag(0))
        self.setMinimumSize(0, 0); self.setMaximumSize(16777215, 16777215)
        self.image_label.setMinimumSize(0, 0); self.image_label.setMaximumSize(16777215, 16777215)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setMinimumSize(0, 0); self.scroll_area.setMaximumSize(16777215, 16777215)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
    def fit_pane(self, factor):
        if self.pixmap is None: self.expand(); return
        ix, iy = self.chrome()
        w = max(1, int(round(self.pixmap.width() * factor))); h = max(1, int(round(self.pixmap.height() * factor)))
        s = self.pixmap.scaled(w, h, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        self.image_label.setPixmap(s); self.image_label.setFixedSize(s.size())
        self.scroll_area.fit_inset = (ix, iy)
        self.scroll_area.setWidgetResizable(False)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_area.setMinimumSize(0, 0); self.scroll_area.setMaximumSize(s.width() + ix, s.height() + iy)
        self.setMinimumHeight(0)
        self.setMaximumHeight(s.height() + iy + self.title_label.sizeHint().height() + self.layout().spacing())
    def eventFilter(self, obj, event):
        if obj is self.scroll_area.viewport() and event.type() == QEvent.Type.Wheel and (event.modifiers() & Qt.KeyboardModifier.ControlModifier):
            if self.on_zoom: self.on_zoom(event.angleDelta().y())
            return True
        if obj is self.image_label and self.pixmap is not None:
            kind = event.type()
            if kind == QEvent.Type.Wheel and (event.modifiers() & Qt.KeyboardModifier.ControlModifier):
                if self.on_zoom: self.on_zoom(event.angleDelta().y())
                return True
            if kind == QEvent.Type.MouseButtonPress and event.button() == Qt.MouseButton.LeftButton:
                self._drag_from = event.globalPosition().toPoint()
                self._drag_bars = (self.scroll_area.horizontalScrollBar().value(), self.scroll_area.verticalScrollBar().value())
            elif kind == QEvent.Type.MouseMove and self._drag_from is not None:
                d = event.globalPosition().toPoint() - self._drag_from
                self.scroll_area.horizontalScrollBar().setValue(self._drag_bars[0] - d.x())
                self.scroll_area.verticalScrollBar().setValue(self._drag_bars[1] - d.y())
                return True
            elif kind == QEvent.Type.MouseButtonRelease:
                self._drag_from = None
        return super().eventFilter(obj, event)
    def set_highlight(self, active):
        self.scroll_area.setStyleSheet(PANE_STYLE_ACTIVE if active else PANE_STYLE)
        if self.pixmap is None: self.image_label.setText("Drop the image here" if active else EMPTY_CANVAS_TEXT)
    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.on_open: self.on_open()
    def dragEnterEvent(self, event):
        if image_path_from_mime(event.mimeData()): event.acceptProposedAction(); self.set_highlight(True)
        else: event.ignore()
    def dragMoveEvent(self, event):
        if image_path_from_mime(event.mimeData()): event.acceptProposedAction()
        else: event.ignore()
    def dragLeaveEvent(self, event): self.set_highlight(False)
    def dropEvent(self, event):
        fp = image_path_from_mime(event.mimeData()); self.set_highlight(False)
        if fp: event.acceptProposedAction(); self.on_drop(fp)
        else: event.ignore()
class CanvasWidget(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background-color:#1e293b;border:1px solid #334155;border-radius:8px;")
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.current_image = None; self._on_image_loaded = None; self._on_fit = None
        self._fit_mode = True; self._zoom_factor = 1.0
        self.setAcceptDrops(True)
        self.original_pane = CanvasPane("Original", "#22c55e", self.open_image_dialog, self.load_image_path)
        self.processed_pane = CanvasPane("Processed", "#3b82f6", self.open_image_dialog, self.load_image_path)
        layout = QHBoxLayout(self); layout.setContentsMargins(10, 8, 10, 10); layout.setSpacing(10)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)  # FIXED: was AlignVCenter
        layout.addWidget(self.original_pane, stretch=1); layout.addWidget(self.processed_pane, stretch=1)
        self._syncing_pan = False
        for pane in (self.original_pane, self.processed_pane):
            pane.scroll_area.horizontalScrollBar().valueChanged.connect(lambda v: self._sync_pan(v, True))
            pane.scroll_area.verticalScrollBar().valueChanged.connect(lambda v: self._sync_pan(v, False))
        self.info_label = QLabel(self)
        self.info_label.setStyleSheet("color:#cbd5e1;background-color:rgba(15,23,42,0.88);border:1px solid #334155;border-radius:6px;padding:6px 12px;font-size:13px;font-weight:600;")
        self.info_label.setVisible(False)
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
    def _sync_pan(self, value, horizontal):
        if self._syncing_pan: return
        self._syncing_pan = True
        for pane in (self.original_pane, self.processed_pane):
            bar = pane.scroll_area.horizontalScrollBar() if horizontal else pane.scroll_area.verticalScrollBar()
            if bar.value() != value: bar.setValue(value)
        self._syncing_pan = False
    def update_info(self, text):
        self.info_label.setText(text)
        self.info_label.setVisible(bool(text))
        if text:
            self.info_label.adjustSize(); self._place_info(); self.info_label.raise_()
    def _place_info(self):
        self.info_label.move(16, self.height() - self.info_label.height() - 16)
    def _update_loading_time(self): self.loading_time_label.setText(f"Elapsed: {int(time.time() - self._loading_start)}s")
    def show_loading(self): self.loading_overlay.setVisible(True); self.loading_overlay.raise_(); self._loading_start = time.time(); self._loading_timer.start(1000); self._resize_overlay()
    def hide_loading(self): self.loading_overlay.setVisible(False); self._loading_timer.stop()
    def _resize_overlay(self): self.loading_overlay.setGeometry(self.rect())
    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton: self.open_image_dialog()
    def open_image_dialog(self):
        fp, _ = QFileDialog.getOpenFileName(self, "Open Image", "", "Image Files (*.png *.jpg *.jpeg *.bmp *.gif *.tiff *.webp)")
        if fp: self.load_image_path(fp)
    def load_image_path(self, fp):
        pm = QPixmap(fp)
        if not pm.isNull():
            self.set_image(pm)
            if self._on_image_loaded: self._on_image_loaded(fp, pm)
        else: self.processed_pane.image_label.setText("Failed to load image")
    def set_original(self, pixmap):
        self.original_pane.set_pixmap(pixmap)
        if self._fit_mode: self.fit_to_screen()
        else: self._apply_zoom()
    def set_image(self, pixmap):
        self.current_image = pixmap
        self.processed_pane.set_pixmap(pixmap)
        self.fit_to_screen()
    def set_drag_active(self, active):
        self.setStyleSheet("background-color:#1e293b;border:2px dashed #22c55e;border-radius:8px;" if active else "background-color:#1e293b;border:1px solid #334155;border-radius:8px;")
    def dragEnterEvent(self, event):
        if image_path_from_mime(event.mimeData()): event.acceptProposedAction(); self.set_drag_active(True)
        else: event.ignore()
    def dragMoveEvent(self, event):
        if image_path_from_mime(event.mimeData()): event.acceptProposedAction()
        else: event.ignore()
    def dragLeaveEvent(self, event): self.set_drag_active(False)
    def dropEvent(self, event):
        fp = image_path_from_mime(event.mimeData()); self.set_drag_active(False)
        if fp: event.acceptProposedAction(); self.load_image_path(fp)
        else: event.ignore()
    def _apply_zoom(self):
        for pane in (self.original_pane, self.processed_pane): pane.render(self._zoom_factor, False)
    def fit_to_screen(self):
        self._fit_mode = True
        panes = (self.original_pane, self.processed_pane)
        lay = self.layout(); m = lay.contentsMargins(); cr = self.contentsRect()
        avail_w = cr.width() - m.left() - m.right() - lay.spacing()
        avail_h = cr.height() - m.top() - m.bottom()
        factor = None
        for pane in panes:
            if pane.pixmap is None: continue
            ix, iy = pane.chrome()
            chrome_h = pane.title_label.sizeHint().height() + lay.spacing() + iy
            if avail_w - 2 * ix <= 0 or avail_h - chrome_h <= 0: continue
            f = min(((avail_w - 2 * ix) / 2) / pane.pixmap.width(), (avail_h - chrome_h) / pane.pixmap.height())
            factor = f if factor is None else min(factor, f)
        if factor is None:
            for pane in panes: pane.expand()
            return
        self._zoom_factor = factor
        for pane in panes: pane.fit_pane(factor)
        if self._on_fit: self._on_fit(factor)
    def set_zoom(self, factor):
        self._fit_mode = False; self._zoom_factor = factor
        for pane in (self.original_pane, self.processed_pane): pane.expand()
        self._apply_zoom()
    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self._fit_mode: QTimer.singleShot(0, self.fit_to_screen)
        if self.loading_overlay.isVisible(): self._resize_overlay()
        if self.info_label.isVisible(): self._place_info()
# --- CURTAIN VIEW (FIXED for scaling/translation) ---
class CurtainView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMouseTracking(True)
        self.original = None; self.processed = None
        self.split = 0.5; self.zoom_factor = 1.0; self.fit_mode = True
        self.on_fit = None; self._dragging = False
    def set_images(self, original, processed):
        self.split = 0.5
        self.update_images(original, processed)
    def update_images(self, original, processed):
        self.original = original; self.processed = processed if processed is not None else original
        if self.fit_mode: self._compute_fit()
        self.update()
    def set_zoom(self, factor):
        self.fit_mode = False; self.zoom_factor = factor; self.update()
    def fit(self):
        self.fit_mode = True; self._compute_fit(); self.update()
        if self.on_fit: self.on_fit(self.zoom_factor)
    def _compute_fit(self):
        if self.original is None or self.original.isNull(): return
        # FIXED: use the larger of original/processed so both fit
        pm = self.processed if self.processed is not None and not self.processed.isNull() else self.original
        w = max(self.original.width(), pm.width())
        h = max(self.original.height(), pm.height())
        self.zoom_factor = min(max(1, self.width()) / w, max(1, self.height()) / h)
    def target_rect(self):
        if self.original is None or self.original.isNull(): return QRect()
        # FIXED: use the larger of original/processed
        pm = self.processed if self.processed is not None and not self.processed.isNull() else self.original
        w = max(1, int(round(max(self.original.width(), pm.width()) * self.zoom_factor)))
        h = max(1, int(round(max(self.original.height(), pm.height()) * self.zoom_factor)))
        return QRect((self.width() - w) // 2, (self.height() - h) // 2, w, h)
    def divider_x(self):
        r = self.target_rect()
        return r.left() + int(round((r.width() - 1) * self.split))
    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#1e293b"))
        r = self.target_rect()
        if r.isEmpty() or self.original is None: return
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        # FIXED: center each image independently inside the shared rect
        pm = self.processed if self.processed is not None and not self.processed.isNull() else self.original
        ow = max(1, int(round(self.original.width() * self.zoom_factor)))
        oh = max(1, int(round(self.original.height() * self.zoom_factor)))
        pw = max(1, int(round(pm.width() * self.zoom_factor)))
        ph = max(1, int(round(pm.height() * self.zoom_factor)))
        orig_rect = QRect(r.left() + (r.width() - ow) // 2, r.top() + (r.height() - oh) // 2, ow, oh)
        proc_rect = QRect(r.left() + (r.width() - pw) // 2, r.top() + (r.height() - ph) // 2, pw, ph)
        x = self.divider_x()
        # Left side: Original
        p.save()
        p.setClipRect(QRect(r.left(), r.top(), x - r.left() + 1, r.height()))
        p.drawPixmap(orig_rect, self.original)
        p.restore()
        # Right side: Processed (fill background first so transparency shows dark, not original)
        p.save()
        p.setClipRect(QRect(x, r.top(), r.right() - x + 1, r.height()))
        p.fillRect(proc_rect, QColor("#1e293b"))  # FIXED: fill transparent areas with dark background
        p.drawPixmap(proc_rect, pm)
        p.restore()
        p.setPen(QPen(QColor("#f8fafc"), 2))
        p.drawLine(x, r.top(), x, r.bottom())
        cy = r.center().y()
        p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor("#f8fafc"))
        p.drawEllipse(QPoint(x, cy), 12, 12)
        p.setPen(QPen(QColor("#0f172a"), 2))
        p.drawLine(x - 5, cy, x + 5, cy); p.drawLine(x, cy - 5, x, cy + 5)
        font = QFont(); font.setPixelSize(14); font.setBold(True); p.setFont(font)
        fm = p.fontMetrics()
        for text, color, left in (("Original", "#22c55e", True), ("Processed", "#3b82f6", False)):
            tw = fm.horizontalAdvance(text) + 22; th = fm.height() + 10
            bx = r.left() + 12 if left else r.right() - tw - 12
            by = r.top() + 12
            p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor(15, 23, 42, 205))
            p.drawRoundedRect(QRect(bx, by, tw, th), 6, 6)
            p.setPen(QColor(color)); p.drawText(QRect(bx, by, tw, th), Qt.AlignmentFlag.AlignCenter, text)
    def _set_split(self, x):
        r = self.target_rect()
        if r.width() <= 1: return
        self.split = min(1.0, max(0.0, (x - r.left()) / float(r.width() - 1)))
        self.update()
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._dragging = True; self._set_split(event.position().x())
    def mouseMoveEvent(self, event):
        if self._dragging: self._set_split(event.position().x())
        else: self.setCursor(Qt.CursorShape.SizeHorCursor if abs(event.position().x() - self.divider_x()) <= 14 else Qt.CursorShape.ArrowCursor)
    def mouseReleaseEvent(self, event):
        self._dragging = False; self.setCursor(Qt.CursorShape.ArrowCursor)
    def keyPressEvent(self, event):
        step = 0.02 if event.modifiers() & Qt.KeyboardModifier.ShiftModifier else 0.01
        if event.key() == Qt.Key.Key_Left: self.split = max(0.0, self.split - step); self.update()
        elif event.key() == Qt.Key.Key_Right: self.split = min(1.0, self.split + step); self.update()
        else: super().keyPressEvent(event)
    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.fit_mode:
            self._compute_fit()
            if self.on_fit: self.on_fit(self.zoom_factor)
        self.update()
def build_comparison_image(original, processed, max_width=2000):
    pad = 28; gap = 24; header = 48
    o = original; p = processed if processed is not None else original
    scale = 1.0
    if pad * 2 + o.width() + gap + p.width() > max_width:
        scale = (max_width - pad * 2 - gap) / float(o.width() + p.width())
    ow = max(1, int(round(o.width() * scale))); oh = max(1, int(round(o.height() * scale)))
    pw = max(1, int(round(p.width() * scale))); ph = max(1, int(round(p.height() * scale)))
    img_h = max(oh, ph)
    img = QImage(pad * 2 + ow + gap + pw, pad + header + img_h + pad, QImage.Format.Format_RGB32)
    img.fill(QColor("#0f172a"))
    painter = QPainter(img)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
    font = QFont(); font.setPixelSize(max(15, int(round(20 * max(scale, 0.7))))); font.setBold(True)
    painter.setFont(font)
    for x, w, text, color in ((pad, ow, "Original", "#22c55e"), (pad + ow + gap, pw, "Processed", "#3b82f6")):
        painter.setPen(QColor(color))
        painter.drawText(QRect(x, pad, w, header), Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter, text)
    for x, w, h, pm in ((pad, ow, oh, o), (pad + ow + gap, pw, ph, p)):
        painter.drawPixmap(QRect(x, pad + header, w, h), pm)
        painter.setPen(QColor("#334155")); painter.drawRect(QRect(x, pad + header, w - 1, h - 1))
    painter.end()
    return img
class FullScreenView(QWidget):
    def __init__(self, pixmap, title):
        super().__init__(None)
        self.setWindowTitle(title)
        self.setStyleSheet("background-color:#000000;")
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        self.pixmap = pixmap
        self.hint = QLabel("Esc or F11 to exit", self)
        self.hint.setStyleSheet("color:#94a3b8;background:transparent;border:none;font-size:13px;")
    def paintEvent(self, event):
        if self.pixmap is None or self.pixmap.isNull(): return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        s = self.pixmap.scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        painter.drawPixmap((self.width() - s.width()) // 2, (self.height() - s.height()) // 2, s)
    def resizeEvent(self, event):
        super().resizeEvent(event); self._place_hint()
    def showEvent(self, event):
        super().showEvent(event); self._place_hint(); self.hint.raise_()
    def _place_hint(self):
        self.hint.adjustSize()
        self.hint.move(18, self.height() - self.hint.height() - 14)
    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Escape, Qt.Key.Key_F11): self.close()
        else: super().keyPressEvent(event)
    def mouseDoubleClickEvent(self, event): self.close()
# --- MAIN WINDOW ---
class HistogramPlot(QWidget):
    def __init__(self, counts, parent=None):
        super().__init__(parent); self.counts = counts; self.setMinimumSize(720, 420)
    def paintEvent(self, event):
        painter = QPainter(self); painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor("#0f172a"))
        left, top, right, bottom = 58, 24, self.width()-22, self.height()-48
        max_count = max(self.counts) or 1
        painter.setPen(QPen(QColor("#94a3b8"), 1))
        painter.drawLine(left, top, left, bottom); painter.drawLine(left, bottom, right, bottom)
        painter.setPen(QColor("#cbd5e1")); painter.drawText(8, top+5, str(max_count))
        painter.drawText(left-8, bottom+24, "0"); painter.drawText(right-26, bottom+24, "255")
        painter.drawText((left+right)//2-38, self.height()-8, "Intensity (0-255)")
        bar_w=(right-left)/256
        painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(QColor("#3b82f6"))
        for i, value in enumerate(self.counts):
            bh=(bottom-top)*value/max_count
            painter.drawRect(QRectF(left+i*bar_w, bottom-bh, max(1.0, bar_w), bh))
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Image Processing Studio — v2.3"); self.resize(1400, 900); self.setStyleSheet(DARK_THEME); self.setAcceptDrops(True)
        self.BTN_PRIMARY_STYLE = "background-color:#2563eb;border:1px solid #3b82f6;border-radius:6px;color:white;font-weight:bold;padding:8px 9px;font-size:14px;"
        self.BTN_OPEN_STYLE = "background-color:#16a34a;border:1px solid #22c55e;border-radius:6px;color:white;font-weight:bold;padding:8px 9px;font-size:14px;"
        self.BTN_APPLY_GREEN = "background-color:#16a34a;border:1px solid #22c55e;border-radius:6px;color:white;font-weight:bold;padding:8px 9px;font-size:14px;"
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
        self.emboss_on = False  # ADDED
        self.median_on = False  # ADDED
        self.freq_filter_type = 'low'
        self.freq_filter_kind = 'gaussian'
        self.freq_order = 2
        self.threadpool = QThreadPool(); self._workers = []
        self._original_status_text = "No image chosen yet"
        self.last_op_ms = None
        self.showing_difference = False
        self._history_syncing = False
        self.clean_view = False; self._clean_was_history = False; self._clean_sizes = None
        self.curtain_active = False
        self._last_export_ref = None; self.report_image_name = ""
        self._close_started = False; self._close_ready = False; self._exit_guard = None
        self.canvas = CanvasWidget(); self.canvas._on_image_loaded = self._on_image_loaded; self.canvas._on_fit = self._sync_zoom
        for pane in (self.canvas.original_pane, self.canvas.processed_pane): pane.on_zoom = self.zoom_by_wheel
        ua = QAction("Undo", self); ua.setShortcut(QKeySequence("Ctrl+Z")); ua.setShortcutContext(Qt.ShortcutContext.WindowShortcut); ua.triggered.connect(self.undo); self.addAction(ua)
        ra = QAction("Redo", self); ra.setShortcut(QKeySequence("Ctrl+Y")); ra.setShortcutContext(Qt.ShortcutContext.WindowShortcut); ra.triggered.connect(self.redo); self.addAction(ra)
        oa = QAction("Open Image", self); oa.setShortcut(QKeySequence("Ctrl+O")); oa.setShortcutContext(Qt.ShortcutContext.WindowShortcut); oa.triggered.connect(self.canvas.open_image_dialog); self.addAction(oa)
        sa = QAction("Save", self); sa.setShortcut(QKeySequence.StandardKey.Save); sa.setShortcutContext(Qt.ShortcutContext.WindowShortcut); sa.triggered.connect(self.save_image); self.addAction(sa)
        f0 = QAction("Fit", self); f0.setShortcut(QKeySequence("Ctrl+0")); f0.setShortcutContext(Qt.ShortcutContext.WindowShortcut); f0.triggered.connect(self.do_fit); self.addAction(f0)
        zi = QAction("Zoom In", self); zi.setShortcut(QKeySequence.StandardKey.ZoomIn); zi.setShortcutContext(Qt.ShortcutContext.WindowShortcut); zi.triggered.connect(lambda: self.zoom_step(1.25)); self.addAction(zi)
        zo = QAction("Zoom Out", self); zo.setShortcut(QKeySequence.StandardKey.ZoomOut); zo.setShortcutContext(Qt.ShortcutContext.WindowShortcut); zo.triggered.connect(lambda: self.zoom_step(0.8)); self.addAction(zo)
        self.esc_action = QAction("Exit Clean View", self); self.esc_action.setShortcut(QKeySequence("Escape"))
        self.esc_action.setShortcutContext(Qt.ShortcutContext.WindowShortcut); self.esc_action.setEnabled(False)
        self.esc_action.triggered.connect(self._on_escape); self.addAction(self.esc_action)
        cv = QAction("Clean View", self); cv.setShortcut(QKeySequence("Ctrl+Shift+C")); cv.setShortcutContext(Qt.ShortcutContext.WindowShortcut)
        cv.triggered.connect(lambda: self.toggle_clean_view(not self.clean_view)); self.addAction(cv)
        fa = QAction("Full Screen", self); fa.setShortcut(QKeySequence("F11")); fa.setShortcutContext(Qt.ShortcutContext.WindowShortcut); fa.triggered.connect(self.open_fullscreen); self.addAction(fa)
        central = QWidget(); self.setCentralWidget(central)
        root = QVBoxLayout(central); root.setContentsMargins(0, 0, 0, 0); root.setSpacing(0)
        # TOP BAR
        tb = QHBoxLayout(); tb.setContentsMargins(10, 12, 10, 12); tb.setSpacing(3)
        self.status_label = QLabel("No image chosen yet"); self.status_label.setStyleSheet("color:#94a3b8;font-size:15px;font-weight:500;border:none;background:transparent;")
        self.status_label.setMaximumWidth(220)
        tb.addWidget(self.status_label); tb.addStretch()
        self.history_btn = QPushButton("History"); self.history_btn.setCheckable(True)
        self.history_btn.setToolTip("Show or hide the list of steps you have applied")
        self.history_btn.clicked.connect(self.toggle_history_panel); tb.addWidget(self.history_btn)
        self.clean_btn = QPushButton("Clean View"); self.clean_btn.setCheckable(True)
        self.clean_btn.setToolTip("Hide the toolbar and the side panel so the two panes fill the window (Esc to restore)")
        self.clean_btn.clicked.connect(lambda: self.toggle_clean_view(self.clean_btn.isChecked()))
        tb.addWidget(self.clean_btn)
        fb = QPushButton("Fit"); fb.setToolTip("Fit the view to the window (Ctrl+0)"); fb.clicked.connect(self.do_fit); tb.addWidget(fb)
        self.zoom_spinbox = QSpinBox(); self.zoom_spinbox.setRange(10, 1000); self.zoom_spinbox.setValue(100)
        self.zoom_spinbox.setSuffix("%"); self.zoom_spinbox.setFixedWidth(84)
        self.zoom_spinbox.setToolTip("Zoom percentage (Ctrl+plus / Ctrl+minus, or Ctrl+scroll wheel)")
        self.zoom_spinbox.valueChanged.connect(self.on_zoom_changed); tb.addWidget(self.zoom_spinbox)
        self.undo_btn = QPushButton("Undo"); self.undo_btn.setToolTip("Undo the last step (Ctrl+Z)"); self.undo_btn.clicked.connect(self.undo); self.undo_btn.setEnabled(False); tb.addWidget(self.undo_btn)
        self.redo_btn = QPushButton("Redo"); self.redo_btn.setToolTip("Redo the step you just undid (Ctrl+Y)"); self.redo_btn.clicked.connect(self.redo); self.redo_btn.setEnabled(False); tb.addWidget(self.redo_btn)
        self.discard_btn = QPushButton("Discard Changes")
        self.discard_btn.setStyleSheet("background-color:#ef4444;border:1px solid #f87171;border-radius:6px;color:white;font-weight:bold;padding:8px 9px;font-size:14px;")
        self.discard_btn.clicked.connect(self.discard_changes)
        self.discard_btn.setToolTip("Throw away every change and go back to the original image")
        self.discard_btn.setEnabled(False)
        tb.addWidget(self.discard_btn)
        ob = QPushButton("Open Image"); ob.setStyleSheet(self.BTN_OPEN_STYLE); ob.setToolTip("Open an image (Ctrl+O)"); ob.clicked.connect(self.canvas.open_image_dialog); tb.addWidget(ob); self.open_btn = ob
        self.close_btn = QPushButton("Close Image"); self.close_btn.setToolTip("Unload the image and go back to an empty canvas")
        self.close_btn.clicked.connect(self.close_image); tb.addWidget(self.close_btn)
        sb = QPushButton("Export"); sb.setStyleSheet(self.BTN_PRIMARY_STYLE); sb.setToolTip("Save the processed image (Ctrl+S)"); sb.clicked.connect(self.save_image); tb.addWidget(sb)
        tw = QWidget(); tw.setFixedHeight(60); tw.setStyleSheet("background-color:#0f172a;border-bottom:1px solid #334155;QPushButton { padding: 7px 5px; font-size: 13px; }")
        tw.setLayout(tb); root.addWidget(tw); self.top_bar = tw
        # TOAST
        self.toast = ToastNotification(central)
        root.addWidget(self.toast)
        # FLOATING EXIT FOR CLEAN VIEW
        self.clean_exit_btn = QPushButton("Exit Clean View", central)
        self.clean_exit_btn.setStyleSheet("background-color:#1e293b;border:1px solid #475569;border-radius:6px;color:#f8fafc;font-weight:600;padding:8px 12px;font-size:14px;")
        self.clean_exit_btn.setToolTip("Leave Clean View and bring the toolbar and the side panel back (Esc)")
        self.clean_exit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clean_exit_btn.clicked.connect(lambda: self.toggle_clean_view(False))
        self.clean_exit_btn.setVisible(False)
        app = QApplication.instance()
        if app is not None:
            app.installEventFilter(self)
            if "QToolTip" not in (app.styleSheet() or ""): app.setStyleSheet((app.styleSheet() or "") + TOOLTIP_STYLE)
        # MAIN SPLITTER
        hsplit = QSplitter(Qt.Orientation.Horizontal); root.addWidget(hsplit, stretch=1); self.hsplit = hsplit
        # LEFT: just the canvas
        lw = QWidget(); ll = QHBoxLayout(lw); ll.setContentsMargins(0, 0, 0, 0); ll.setSpacing(8)
        self.history_panel = self.build_history_panel()
        ll.addWidget(self.history_panel)
        ll.addWidget(self.canvas, stretch=1)
        self.curtain = CurtainView(); self.curtain.on_fit = self._sync_zoom
        self.curtain.setVisible(False)
        ll.addWidget(self.curtain, stretch=1)
        hsplit.addWidget(lw)
        # RIGHT: operations
        rw = QWidget(); rw.setMinimumWidth(414); rw.setMaximumWidth(414); self.sidebar = rw; rw.setStyleSheet("background-color:#0f172a;border-left:1px solid #334155;")
        rl = QVBoxLayout(rw); rl.setContentsMargins(16, 14, 16, 14); rl.setSpacing(10)
        self.ops_header = QLabel("<h2 style='font-size: 20px; font-weight: bold; margin: 2px 0;'>Operations</h2>"); self.ops_header.setStyleSheet("border:none;background:transparent;color:#f8fafc;"); rl.addWidget(self.ops_header)
        self.menu_widget = QWidget()
        self.menu_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        mlay = QVBoxLayout(self.menu_widget); mlay.setContentsMargins(0, 0, 4, 0); mlay.setSpacing(10)
        self.point_btn = QPushButton("Point Operations"); self.point_btn.setToolTip("Change each pixel on its own: brightness, contrast, gamma, threshold, invert, grayscale"); self.point_btn.setCheckable(True); self.point_btn.setStyleSheet(OP_BUTTON_STYLE); self.point_btn.clicked.connect(lambda: self.select_operation('point')); mlay.addWidget(self.point_btn)
        self.spatial_btn = QPushButton("Spatial Filtering"); self.spatial_btn.setToolTip("Filters that work on each pixel's neighbourhood: blur, sharpen, edge detection"); self.spatial_btn.setCheckable(True); self.spatial_btn.setStyleSheet(OP_BUTTON_STYLE); self.spatial_btn.clicked.connect(lambda: self.select_operation('spatial')); mlay.addWidget(self.spatial_btn)
        self.frequency_btn = QPushButton("Frequency-Domain"); self.frequency_btn.setToolTip("Filter the image through its Fourier transform: low pass, high pass, spectrum viewer"); self.frequency_btn.setCheckable(True); self.frequency_btn.setStyleSheet(OP_BUTTON_STYLE); self.frequency_btn.clicked.connect(lambda: self.select_operation('frequency')); mlay.addWidget(self.frequency_btn)
        self.histogram_btn = QPushButton("Histogram Processing"); self.histogram_btn.setToolTip("Analyze and improve image brightness using histogram, equalization, and contrast stretch"); self.histogram_btn.setCheckable(True); self.histogram_btn.setStyleSheet(OP_BUTTON_STYLE); self.histogram_btn.clicked.connect(lambda: self.select_operation('histogram')); mlay.addWidget(self.histogram_btn)
        self.geometric_btn = QPushButton("Geometric Transformations"); self.geometric_btn.setToolTip("Resize, rotate and move the image, with a choice of interpolation"); self.geometric_btn.setCheckable(True); self.geometric_btn.setStyleSheet(OP_BUTTON_STYLE); self.geometric_btn.clicked.connect(lambda: self.select_operation('geometric')); mlay.addWidget(self.geometric_btn)  # FIXED: removed "(coming soon)"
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
        self.back_btn.setToolTip("Go back to the list of operation categories")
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
        self.curtain_btn = QPushButton("Curtain Compare")
        self.curtain_btn.setStyleSheet("background-color:#334155;border:1px solid #64748b;color:#f8fafc;font-weight:bold;padding:9px 16px;border-radius:6px;font-size:14px;")
        self.curtain_btn.setToolTip("Overlay the original and the result with a draggable divider")
        self.curtain_btn.setEnabled(False)
        self.curtain_btn.clicked.connect(self.toggle_curtain)
        rl.addWidget(self.curtain_btn)
        self.diff_btn = QPushButton("Show Difference")
        self.diff_btn.setStyleSheet("background-color:#334155;border:1px solid #64748b;color:#f8fafc;font-weight:bold;padding:9px 16px;border-radius:6px;font-size:14px;")
        self.diff_btn.setToolTip("Show the absolute difference between the original and the result")
        self.diff_btn.clicked.connect(self.toggle_difference)
        rl.addWidget(self.diff_btn)
        self.compare_btn = QPushButton("Export Comparison PNG")
        self.compare_btn.setStyleSheet("background-color:#334155;border:1px solid #64748b;color:#f8fafc;font-weight:bold;padding:9px 16px;border-radius:6px;font-size:14px;")
        self.compare_btn.setToolTip("Save the original and the processed result side by side as one PNG")
        self.compare_btn.clicked.connect(self.export_comparison)
        rl.addWidget(self.compare_btn)
        self.report_btn = QPushButton("Report")
        self.report_btn.setStyleSheet("background-color:#334155;border:1px solid #64748b;color:#f8fafc;font-weight:bold;padding:9px 16px;border-radius:6px;font-size:14px;")
        self.report_btn.setToolTip("Save a PDF report of this session: every step with a before and after image, and the final result")
        self.report_btn.clicked.connect(self.export_report)
        rl.addWidget(self.report_btn)
        hsplit.addWidget(rw); hsplit.setSizes([1000, 400]); hsplit.setHandleWidth(10)
        self.apply_icons()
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
            or self.emboss_on  # ADDED
            or self.median_on  # ADDED
        )
    def _has_non_default_geometric_state(self) -> bool:
        return (
            (hasattr(self, 'rot_spin') and self.rot_spin.value() != 0)
            or (hasattr(self, 'scale_spin') and self.scale_spin.value() != 1.0)
            or (hasattr(self, 'x_spin') and self.x_spin.value() != 0)
            or (hasattr(self, 'y_spin') and self.y_spin.value() != 0)
        )
    def _refresh_apply_buttons(self):
        can_use = self.original_pixmap is not None and not self._is_busy
        has_point = can_use and (bool(self.short_term_history) or self._has_non_default_point_state())
        has_spatial = can_use and (bool(self.short_term_history) or self._has_non_default_spatial_state())
        has_freq = can_use and bool(self.short_term_history) and self.current_operation_type == 'frequency'
        has_geometric = can_use and (bool(self.short_term_history) or self._has_non_default_geometric_state()) and self.current_operation_type == 'geometric'
        if hasattr(self, "apply_point_btn"):
            self.apply_point_btn.setEnabled(has_point)
            self.apply_point_btn.setStyleSheet(self.BTN_APPLY_GREEN if has_point else self.BTN_PRIMARY_STYLE)
        if hasattr(self, "apply_spatial_btn"):
            self.apply_spatial_btn.setEnabled(has_spatial)
            self.apply_spatial_btn.setStyleSheet(self.BTN_APPLY_GREEN if has_spatial else self.BTN_PRIMARY_STYLE)
        if hasattr(self, "apply_freq_btn"):
            self.apply_freq_btn.setEnabled(has_freq)
            self.apply_freq_btn.setStyleSheet(self.BTN_APPLY_GREEN if has_freq else self.BTN_PRIMARY_STYLE)
        if hasattr(self, "apply_geo_btn"):
            self.apply_geo_btn.setEnabled(has_geometric)
            self.apply_geo_btn.setStyleSheet(self.BTN_APPLY_GREEN if has_geometric else self.BTN_PRIMARY_STYLE)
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
            'emboss': self.emboss_on,  # ADDED
            'median': self.median_on,  # ADDED
            'freq_type': self.freq_filter_type,
            'freq_kind': self.freq_filter_kind,
            'freq_cutoff': self.freq_cutoff_slider.value(),
            'freq_order': self.freq_order_spin.value(),
            'geo_interpolation': self.geo_interp_combo.currentIndex() if hasattr(self, 'geo_interp_combo') else 1,
            'geo_angle': self.rot_spin.value() if hasattr(self, 'rot_spin') else 0,
            'geo_scale': self.scale_spin.value() if hasattr(self, 'scale_spin') else 1.0,
            'geo_tx': self.x_spin.value() if hasattr(self, 'x_spin') else 0,
            'geo_ty': self.y_spin.value() if hasattr(self, 'y_spin') else 0,
        }
    def set_widget_state(self, state):
        if not state:
            self.reset_point_ops()
            self.reset_spatial()
            self.reset_frequency()
            self.reset_geometric()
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
        self.emboss_on = state.get('emboss', False)  # ADDED
        self.median_on = state.get('median', False)  # ADDED
        if hasattr(self, 'edge_btn'):
            self.edge_btn.setChecked(self.edge_on)
        if hasattr(self, 'emboss_btn'):  # ADDED
            self.emboss_btn.setChecked(self.emboss_on)
        if hasattr(self, 'median_btn'):  # ADDED
            self.median_btn.setChecked(self.median_on)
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
        # Restore geometric state
        if hasattr(self, 'geo_interp_combo'):
            self.geo_interp_combo.blockSignals(True)
            self.geo_interp_combo.setCurrentIndex(state.get('geo_interpolation', 1))
            self.geo_interp_combo.blockSignals(False)
        if hasattr(self, 'rot_spin'):
            self.rot_spin.blockSignals(True); self.scale_spin.blockSignals(True)
            self.x_spin.blockSignals(True); self.y_spin.blockSignals(True)
            self.rot_spin.setValue(state.get('geo_angle', 0))
            self.scale_spin.setValue(state.get('geo_scale', 1.0))
            self.x_spin.setValue(state.get('geo_tx', 0))
            self.y_spin.setValue(state.get('geo_ty', 0))
            self.rot_spin.blockSignals(False); self.scale_spin.blockSignals(False)
            self.x_spin.blockSignals(False); self.y_spin.blockSignals(False)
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
    def dragEnterEvent(self, event):
        if image_path_from_mime(event.mimeData()): event.acceptProposedAction(); self.canvas.set_drag_active(True)
        else: event.ignore()
    def dragMoveEvent(self, event):
        if image_path_from_mime(event.mimeData()): event.acceptProposedAction()
        else: event.ignore()
    def dragLeaveEvent(self, event): self.canvas.set_drag_active(False)
    def dropEvent(self, event):
        fp = image_path_from_mime(event.mimeData()); self.canvas.set_drag_active(False)
        if fp: event.acceptProposedAction(); self.canvas.load_image_path(fp)
        else: event.ignore()
    def refresh_history_ui(self):
        self._clear_difference()
        self.curtain_btn.setEnabled(self.curtain_active or self.curtain_ready())
        if self.curtain_active: self.curtain.update_images(self.original_pixmap, self.canvas.current_image)
        n_long = len(self.long_term_history); n_short = len(self.short_term_history)
        self.undo_btn.setEnabled(n_short > 0 or self.current_step >= 0)
        self.redo_btn.setEnabled(len(self.redo_stack) > 0)
        self.discard_btn.setEnabled(n_long > 0 or n_short > 0)
        self.report_btn.setEnabled(self.original_pixmap is not None)
        if n_short > 0: self.undo_btn.setToolTip(f"Undo last session change: {self.short_term_history[-1][1]}")
        elif self.current_step >= 0: self.undo_btn.setToolTip(f"Undo last committed: {self.long_term_history[self.current_step][1]}")
        else: self.undo_btn.setToolTip("Nothing to undo")
        if self.redo_stack: self.redo_btn.setToolTip(f"Redo: {self.redo_stack[-1][1][1]}")
        else: self.redo_btn.setToolTip("Nothing to redo")
        self._refresh_apply_buttons()
        self._refresh_history_list()
        self._update_info()
    def _on_image_loaded(self, fp, pm):
        if self.curtain_active: self.exit_curtain()
        self._original_status_text = os.path.basename(fp)
        self.report_image_name = os.path.basename(fp)
        self._last_export_ref = None
        self._set_status(self._original_status_text)
        self.last_op_ms = None
        self.original_pixmap = pm
        self.long_term_history = []; self.short_term_history = []
        self.current_step = -1; self.redo_stack = []
        self.point_invert = False; self.point_grayscale = False
        self.edge_on = False
        self.emboss_on = False  # ADDED
        self.median_on = False  # ADDED
        if hasattr(self, 'edge_btn'):
            self.edge_btn.setChecked(False)
        if hasattr(self, 'emboss_btn'):  # ADDED
            self.emboss_btn.setChecked(False)
        if hasattr(self, 'median_btn'):  # ADDED
            self.median_btn.setChecked(False)
        self.freq_filter_type = 'low'; self.freq_filter_kind = 'gaussian'; self.freq_order = 2
        self.reset_geometric()
        self.canvas.set_image(pm)
        self.canvas.set_original(pm)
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
        prefix = {'point': 'Point', 'spatial': 'Spatial', 'frequency': 'Frequency', 'histogram': 'Histogram', 'geometric': 'Geometric'}.get(self.current_operation_type, 'Operation')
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
    def ask_confirmation(self, title, text, info, action_label):
        box = QMessageBox(self)
        box.setWindowTitle(title)
        box.setIcon(QMessageBox.Icon.NoIcon)
        box.setText(text); box.setInformativeText(info)
        action_btn = box.addButton(action_label, QMessageBox.ButtonRole.DestructiveRole)
        cancel_btn = box.addButton("Cancel", QMessageBox.ButtonRole.RejectRole)
        action_btn.setStyleSheet("background-color:#ef4444;border:1px solid #f87171;color:white;font-weight:bold;padding:10px 22px;border-radius:6px;font-size:14px;min-width:120px;")
        box.setDefaultButton(cancel_btn); box.setEscapeButton(cancel_btn)
        box.setStyleSheet(DISCARD_DIALOG_STYLE)
        box.exec()
        return box.clickedButton() is action_btn
    def confirm_discard(self):
        return self.ask_confirmation("Discard Changes", "Discard all changes and go back to the original image?",
                                     "The processed result and the whole undo history will be lost.", "Discard Changes")
    def confirm_close_image(self):
        board = getattr(self, "sound_board", None)
        if board is not None: board.play("warn", restart=True)
        return self.ask_confirmation("Close Image", "Close the current image and go back to an empty canvas?",
                                     "The image, the processed result and the whole undo history will be lost.", "Close Image")
    def discard_changes(self):
        if not (self.long_term_history or self.short_term_history): return
        if not self.confirm_discard(): return
        self.reset_point_ops(); self.reset_spatial(); self.reset_frequency(); self.reset_histogram(); self.reset_geometric()
        self.long_term_history = []; self.short_term_history = []
        self.current_step = -1; self.redo_stack = []
        self.point_invert = False; self.point_grayscale = False
        self.edge_on = False
        self.emboss_on = False  # ADDED
        self.median_on = False  # ADDED
        if hasattr(self, 'edge_btn'):
            self.edge_btn.setChecked(False)
        if hasattr(self, 'emboss_btn'):  # ADDED
            self.emboss_btn.setChecked(False)
        if hasattr(self, 'median_btn'):  # ADDED
            self.median_btn.setChecked(False)
        self.freq_filter_type = 'low'; self.freq_filter_kind = 'gaussian'; self.freq_order = 2
        if self.original_pixmap is not None: self.canvas.set_image(self.original_pixmap)
        self.apply_point_btn.setEnabled(False); self.apply_point_btn.setStyleSheet(self.BTN_PRIMARY_STYLE)
        self.apply_spatial_btn.setEnabled(False); self.apply_spatial_btn.setStyleSheet(self.BTN_PRIMARY_STYLE)
        self.apply_freq_btn.setEnabled(False); self.apply_freq_btn.setStyleSheet(self.BTN_PRIMARY_STYLE)
        if hasattr(self, 'apply_geo_btn'):
            self.apply_geo_btn.setEnabled(False); self.apply_geo_btn.setStyleSheet(self.BTN_PRIMARY_STYLE)
        self.refresh_history_ui()
        board = getattr(self, "sound_board", None)
        if board is not None: board.play("discard")
    def on_zoom_changed(self, v): self.do_zoom(v / 100.0)
    def do_fit(self):
        if self.curtain_active:
            self.curtain.fit(); self._sync_zoom(self.curtain.zoom_factor)
        else: self.canvas.fit_to_screen()
    def do_zoom(self, factor):
        if self.curtain_active: self.curtain.set_zoom(factor)
        else: self.canvas.set_zoom(factor)
    def curtain_ready(self):
        return self.canvas.current_image is not None and bool(self.long_term_history or self.short_term_history)
    def toggle_curtain(self):
        if self.curtain_active: self.exit_curtain()
        else: self.enter_curtain()
    def enter_curtain(self):
        if self.curtain_active or not self.curtain_ready(): return
        self._clear_difference()
        self.curtain_active = True
        self.curtain.set_images(self.original_pixmap, self.canvas.current_image)
        self.canvas.setVisible(False); self.curtain.setVisible(True)
        if self.canvas._fit_mode: self.curtain.fit()
        else: self.curtain.set_zoom(self.canvas._zoom_factor)
        self.curtain.setFocus()
        self.curtain_btn.setText("Exit Curtain Compare")
        self.clean_exit_btn.setVisible(False)
        self._update_esc_action()
        board = getattr(self, "sound_board", None)
        if board is not None: board.play("curtain")
    def exit_curtain(self):
        if not self.curtain_active: return
        self.curtain_active = False
        self.curtain.setVisible(False); self.canvas.setVisible(True)
        if self.curtain.fit_mode: self.canvas.fit_to_screen()
        else: self.canvas.set_zoom(self.curtain.zoom_factor)
        self.curtain_btn.setText("Curtain Compare")
        self.clean_exit_btn.setVisible(self.clean_view)
        if self.clean_view: self._place_clean_exit()
        self._update_esc_action()
        self.canvas.setFocus()
    def _set_status(self, text):
        self._original_status_text = text
        self.status_label.setText(self.status_label.fontMetrics().elidedText(text, Qt.TextElideMode.ElideMiddle, 210))
    def close_image(self):
        if self.original_pixmap is None and self.canvas.current_image is None: return
        if self.curtain_active: self.exit_curtain()
        if not self.confirm_close_image(): return
        self._preview_timer.stop(); self._pending_preview = None
        self.toast.hide_toast()
        self.short_term_history = []; self.long_term_history = []
        self.current_step = -1; self.redo_stack = []
        self.reset_point_ops(); self.reset_spatial(); self.reset_frequency(); self.reset_histogram(); self.reset_geometric()
        self.point_invert = False; self.point_grayscale = False; self.edge_on = False
        if hasattr(self, 'edge_btn'): self.edge_btn.setChecked(False)
        self.freq_filter_type = 'low'; self.freq_filter_kind = 'gaussian'; self.freq_order = 2
        self.showing_difference = False
        self.original_pixmap = None; self.canvas.current_image = None
        for pane, title, accent in ((self.canvas.original_pane, "Original", "#22c55e"), (self.canvas.processed_pane, "Processed", "#3b82f6")):
            pane.set_pixmap(None); pane.set_title(title, accent); pane.expand()
        self.canvas.hide_loading()
        self.canvas._fit_mode = True; self.canvas._zoom_factor = 1.0
        self.zoom_spinbox.blockSignals(True); self.zoom_spinbox.setValue(100); self.zoom_spinbox.blockSignals(False)
        self._set_status("No image chosen yet")
        self.last_op_ms = None
        self.diff_btn.setText("Show Difference")
        self.back_to_menu()
        self.refresh_history_ui()
    def _on_escape(self):
        if self.curtain_active: self.exit_curtain()
        elif self.clean_view: self.toggle_clean_view(False)
    def _update_esc_action(self):
        self.esc_action.setEnabled(self.curtain_active or self.clean_view)
    def _place_clean_exit(self):
        btn = getattr(self, "clean_exit_btn", None)
        if btn is None: return
        btn.adjustSize()
        area = self.centralWidget()
        btn.move(max(0, area.width() - btn.width() - 16), 16)
        btn.raise_()
    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._place_clean_exit()
    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.MouseButtonPress and event.button() == Qt.MouseButton.LeftButton and isinstance(obj, QAbstractButton) and obj.isEnabled():
            board = getattr(self, "sound_board", None)
            if board is not None: board.play("click", restart=True)
        return super().eventFilter(obj, event)
    def toggle_clean_view(self, on):
        on = bool(on)
        if on == self.clean_view: return
        self.clean_view = on
        if on:
            self._clean_was_history = self.history_panel.isVisible()
            self._clean_sizes = self.hsplit.sizes()
            self.history_panel.setVisible(False)
            self.top_bar.setVisible(False)
            self.sidebar.setVisible(False)
            self.clean_exit_btn.setVisible(not self.curtain_active)
            self._place_clean_exit()
        else:
            self.top_bar.setVisible(True)
            self.sidebar.setVisible(True)
            if self._clean_sizes: self.hsplit.setSizes(self._clean_sizes)
            self.history_panel.setVisible(self._clean_was_history)
            self.clean_exit_btn.setVisible(False)
        self.history_btn.setChecked(self.history_panel.isVisible())
        self.clean_btn.setChecked(on)
        self._update_esc_action()
        if on:
            board = getattr(self, "sound_board", None)
            if board is not None: board.play("clean")
    def zoom_step(self, mult):
        self.zoom_spinbox.setValue(max(10, min(1000, int(round(self.zoom_spinbox.value() * mult)))))
    def zoom_by_wheel(self, delta): self.zoom_step(1.15 if delta > 0 else 0.87)
    def build_history_panel(self):
        panel = QWidget(); panel.setFixedWidth(200)
        panel.setStyleSheet("background-color:#0f172a;border-right:1px solid #334155;")
        lay = QVBoxLayout(panel); lay.setContentsMargins(12, 12, 12, 12); lay.setSpacing(8)
        title = QLabel("History"); title.setStyleSheet("color:#f8fafc;font-size:16px;font-weight:bold;border:none;background:transparent;")
        lay.addWidget(title)
        self.history_list = QListWidget(); self.history_list.setStyleSheet(HISTORY_LIST_STYLE)
        self.history_list.setWordWrap(True)
        self.history_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.history_list.setTextElideMode(Qt.TextElideMode.ElideNone)
        self.history_list.currentRowChanged.connect(self._on_history_row)
        lay.addWidget(self.history_list, stretch=1)
        panel.setVisible(False)
        return panel
    def toggle_history_panel(self, on):
        self.history_panel.setVisible(bool(on))
        if on: self._refresh_history_list()
    def _refresh_history_list(self):
        if not hasattr(self, "history_list"): return
        self._history_syncing = True
        self.history_list.clear()
        if self.original_pixmap is None and not self.long_term_history:
            self._history_syncing = False; return
        self.history_list.addItem("Original image")
        for _, name, _ in self.long_term_history: self.history_list.addItem(readable_step_name(name))
        self.history_list.setCurrentRow(self.current_step + 1)
        self._history_syncing = False
    def _on_history_row(self, row):
        if self._history_syncing or row < 0: return
        QTimer.singleShot(0, lambda: self.jump_to_step(row))
    def jump_to_step(self, row):
        target = row - 1
        if target < -1 or target >= len(self.long_term_history): return
        if target == self.current_step and not self.short_term_history:
            self._refresh_history_list(); return
        self.short_term_history = []; self.redo_stack = []
        self.current_step = target
        self.set_widget_state(self.long_term_history[target][2] if target >= 0 else None)
        self.canvas.set_image(self.long_term_history[target][0] if target >= 0 else self.original_pixmap)
        self.refresh_history_ui()
    def toggle_difference(self):
        if self.original_pixmap is None or self.canvas.current_image is None: return
        if self.showing_difference: self._clear_difference(); return
        diff = self._difference_pixmap(self.original_pixmap, self.canvas.current_image)
        if diff is None: return
        self.showing_difference = True
        self.canvas.processed_pane.set_title("Difference", "#f59e0b")
        self.canvas.processed_pane.set_pixmap(diff)
        if self.canvas._fit_mode: self.canvas.fit_to_screen()
        else: self.canvas._apply_zoom()
        self.diff_btn.setText("Show Processed")
    def _clear_difference(self):
        if not self.showing_difference: return
        self.showing_difference = False
        self.canvas.processed_pane.set_title("Processed", "#3b82f6")
        self.canvas.processed_pane.set_pixmap(self.canvas.current_image)
        if self.canvas._fit_mode: self.canvas.fit_to_screen()
        else: self.canvas._apply_zoom()
        self.diff_btn.setText("Show Difference")
    def _difference_pixmap(self, a, b):
        na = pixmap_to_numpy(a).astype(np.int16); nb = pixmap_to_numpy(b).astype(np.int16)
        if nb.shape != na.shape: return None
        return numpy_to_pixmap(np.abs(na - nb))
    def _info_text(self):
        pm = self.canvas.current_image
        if pm is None: return ""
        name = self._original_status_text or "image"
        channels = "Grayscale" if self.point_grayscale else "RGB"
        text = f"{name}   ·   {pm.width()} × {pm.height()}   ·   {channels}"
        if self.last_op_ms is not None: text += f"   ·   last op {self.last_op_ms} ms"
        return text
    def _update_info(self): self.canvas.update_info(self._info_text())
    def _on_op_time(self, ms):
        self.last_op_ms = int(round(ms))
        self._update_info()
    def export_comparison(self):
        if self.original_pixmap is None: return
        processed = self.canvas.current_image if self.canvas.current_image is not None else self.original_pixmap
        fp, _ = QFileDialog.getSaveFileName(self, "Export Comparison", "", "PNG (*.png)")
        if not fp: return
        if not fp.lower().endswith('.png'): fp += '.png'
        if build_comparison_image(self.original_pixmap, processed).save(fp):
            self._last_export_ref = self.canvas.current_image
        self.show_toast(f"Comparison saved: {os.path.basename(fp)}")
    def open_fullscreen(self):
        pm = self.canvas.current_image if self.canvas.current_image is not None else self.original_pixmap
        if pm is None: return
        self.fs_view = FullScreenView(pm, "Image Processing Studio — Full Screen")
        self.fs_view.showFullScreen(); self.fs_view.setFocus()
    def _sync_zoom(self, factor):
        v = max(10, min(1000, int(round(factor * 100))))
        if self.zoom_spinbox.value() != v:
            self.zoom_spinbox.blockSignals(True); self.zoom_spinbox.setValue(v); self.zoom_spinbox.blockSignals(False)
    def save_image(self):
        if self.canvas.current_image is None: return
        board = getattr(self, "sound_board", None)
        if board is not None: board.play("export")
        fp, _ = QFileDialog.getSaveFileName(self, "Export Image", "", "PNG (*.png);;JPEG (*.jpg *.jpeg);;BMP (*.bmp)")
        if fp:
            if not any(fp.lower().endswith(e) for e in ['.png', '.jpg', '.jpeg', '.bmp']): fp += '.png'
            if self.canvas.current_image.save(fp): self._last_export_ref = self.canvas.current_image
    def report_steps(self):
        steps = []; prev = self.original_pixmap
        for pm, name, state in self.long_term_history[:self.current_step + 1]:
            steps.append((name, prev, pm)); prev = pm
        return steps
    def export_report(self):
        if self.original_pixmap is None:
            self.show_toast("Open an image first"); return
        fp, _ = QFileDialog.getSaveFileName(self, "Save Report", "report.pdf", "PDF (*.pdf)")
        if not fp: return
        if not fp.lower().endswith(".pdf"): fp += ".pdf"
        steps = self.report_steps()
        final = self.canvas.current_image if self.canvas.current_image is not None else self.original_pixmap
        ok = False
        try:
            ok = write_session_report(fp, self.report_image_name or "image", steps, final, time.strftime("%d %B %Y, %H:%M"))
        except Exception:
            ok = False
        if not ok:
            self.show_toast("Could not write the report"); return
        self._last_export_ref = self.canvas.current_image
        self.show_toast(f"Report saved: {os.path.basename(fp)}")
    def has_unexported_work(self):
        if self.original_pixmap is None: return False
        if not self.long_term_history and not self.short_term_history: return False
        return self.canvas.current_image is not self._last_export_ref
    def confirm_close_unsaved(self):
        return self.ask_confirmation("Unsaved Changes", "Your changes have not been exported.",
                                     "Closing now loses the processed image and the whole undo history.", "Close Anyway")
    def closeEvent(self, event):
        if self._close_ready:
            event.accept(); return
        if self._close_started:
            event.ignore(); return
        if self.has_unexported_work() and not self.confirm_close_unsaved():
            event.ignore(); return
        self._close_started = True
        if self._start_exit_sound(): event.ignore()
        else:
            self._close_ready = True; event.accept()
    def _start_exit_sound(self):
        board = getattr(self, "sound_board", None)
        if board is None: return False
        board.stop("warn")
        player = board.play("exit")
        if player is None: return False
        self._exit_guard = QTimer(self); self._exit_guard.setSingleShot(True)
        self._exit_guard.timeout.connect(self._finish_close)
        self._exit_guard.start((player.duration() if player.duration() > 0 else 13000) + 2000)
        player.durationChanged.connect(lambda d: self._exit_guard.start(d + 2000) if d > 0 and self._exit_guard.isActive() else None)
        player.playbackStateChanged.connect(lambda state: self._finish_close() if state == player.PlaybackState.StoppedState else None)
        player.mediaStatusChanged.connect(lambda status: self._finish_close() if status in (player.MediaStatus.EndOfMedia, player.MediaStatus.InvalidMedia) else None)
        return True
    def _finish_close(self):
        if self._close_ready: return
        self._close_ready = True
        if self._exit_guard is not None: self._exit_guard.stop()
        self.close()
    def apply_icons(self):
        for btn in self.findChildren(QPushButton):
            spec = SECTION_ICONS.get(btn.text())
            if spec is None: continue
            kind, color = spec
            btn.setIcon(make_section_icon(kind, color)); btn.setIconSize(QSize(24, 24))
    def make_slider_row(self, mn, mx, dflt, scale=1.0, suffix="", step=1, tip=""):
        c = QWidget(); h = QHBoxLayout(c); h.setContentsMargins(0, 0, 0, 0); h.setSpacing(12)
        s = QSlider(Qt.Orientation.Horizontal); s.setRange(mn, mx); s.setValue(dflt); s.setSingleStep(step); s.setStyleSheet(SLIDER_STYLE)
        s.setCursor(Qt.CursorShape.PointingHandCursor)
        if scale == 1.0:
            v = QSpinBox(); v.setRange(mn, mx); v.setSingleStep(step); v.setValue(dflt)
        else:
            v = QDoubleSpinBox(); v.setRange(mn / scale, mx / scale); v.setSingleStep(step / scale)
            v.setDecimals(2 if scale >= 100.0 else 1); v.setValue(dflt / scale)
        v.setSuffix(suffix); v.setFixedWidth(92); v.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        v.setKeyboardTracking(False)
        syncing = {'on': False}
        def upd(val):
            syncing['on'] = True
            v.setValue(val / scale if scale != 1.0 else int(round(val)))
            syncing['on'] = False
        def typed(val):
            if syncing['on']: return
            s.setValue(int(round(val * scale)))
        s.valueChanged.connect(upd)
        v.valueChanged.connect(typed)
        upd(dflt)
        if tip:
            s.setToolTip(tip); v.setToolTip(tip)
        h.addWidget(s); h.addWidget(v)
        return c, s, v, upd
    def _show_loading(self):
        self.canvas.show_loading()
        board = getattr(self, "sound_board", None)
        if board is not None: board.play("busy", restart=True)
    def _hide_loading(self):
        self.canvas.hide_loading()
        board = getattr(self, "sound_board", None)
        if board is not None: board.stop("busy")
    def _set_not_busy(self):
        self._is_busy = False
        self._refresh_apply_buttons()
    def _show_coming_soon(self, f): QMessageBox.information(self, "Coming Soon", f"{f} will be implemented in the upcoming milestone.")
    def show_toast(self, message, duration=2500): self.toast.show_toast(message, duration)
    def _schedule(self, kind, sub, delay=120):  # FIXED: added delay parameter
        if self._is_busy: return
        self._pending_preview = (kind, sub); self._preview_timer.start(delay)
    def _compute_pending_preview(self):
        if self._pending_preview is None or self.original_pixmap is None: return
        kind, sub = self._pending_preview; self._pending_preview = None
        if kind == 'point': self._render_point()
        elif kind == 'spatial': self._render_spatial()
        elif kind == 'frequency': self._render_frequency()
        elif kind == 'geometric': self._render_geometric()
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
        w.signals.timed.connect(self._on_op_time)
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
        c, self.brightness_slider, self.brightness_label, self.brightness_upd = self.make_slider_row(-100, 100, 0, tip="Add a constant to every pixel: negative darkens, positive brightens"); f.addRow("Brightness:", c)
        c, self.contrast_slider, self.contrast_label, self.contrast_upd = self.make_slider_row(1, 200, 100, scale=100.0, suffix="x", tip="Stretch pixel values around mid grey: above 1.0 increases contrast, below 1.0 flattens it"); f.addRow("Contrast:", c)
        c, self.gamma_slider, self.gamma_label, self.gamma_upd = self.make_slider_row(1, 50, 10, scale=10.0, tip="Non-linear brightness curve: below 1.0 lifts the shadows, above 1.0 darkens them"); f.addRow("Gamma:", c)
        lay.addLayout(f); lay.addSpacing(16)
        lay.addWidget(QLabel("<b style='color:#22c55e;font-size:18px;'>Thresholding</b>"))
        tf = QFormLayout()
        c, self.threshold_slider, self.threshold_label, self.threshold_upd = self.make_slider_row(0, 255, 128, tip="Pixels above this level become white and the rest black"); tf.addRow("Threshold:", c)
        lay.addLayout(tf); lay.addSpacing(16)
        lay.addWidget(QLabel("<b style='color:#22c55e;font-size:18px;'>Conversions & Effects</b>"))
        bl = QHBoxLayout()
        bi = QPushButton("Invert"); bi.setToolTip("Flip every pixel to its negative"); bi.setStyleSheet(ACTION_BTN_STYLE); bi.clicked.connect(self.toggle_invert); bl.addWidget(bi)
        bg = QPushButton("Grayscale"); bg.setToolTip("Convert the image to a single luminance channel"); bg.setStyleSheet(ACTION_BTN_STYLE); bg.clicked.connect(self.toggle_grayscale); bl.addWidget(bg)
        lay.addLayout(bl); lay.addSpacing(16)
        r = QPushButton("Reset"); r.setStyleSheet("background-color:#ef4444;border:1px solid #f87171;border-radius:6px;color:white;font-weight:bold;padding:8px 9px;font-size:14px;")
        r.setToolTip("Reset the controls on this page and drop the preview")
        r.clicked.connect(self.reset_current_session); lay.addWidget(r)
        self.apply_point_btn = QPushButton("Apply Point Operation"); self.apply_point_btn.setToolTip("Commit the preview to the history"); self.apply_point_btn.setStyleSheet(self.BTN_PRIMARY_STYLE)
        self.apply_point_btn.setEnabled(False); self.apply_point_btn.clicked.connect(self.apply_point_filter); lay.addWidget(self.apply_point_btn)
        lay.addStretch()
        for s, k in [(self.brightness_slider, 'brightness'), (self.contrast_slider, 'contrast'), (self.gamma_slider, 'gamma'), (self.threshold_slider, 'threshold')]:
            s.valueChanged.connect(lambda _v, kk=k: self._schedule('point', kk))
        return p
    def reset_current_session(self):
        self.short_term_history.clear(); self.redo_stack.clear()
        self.reset_point_ops(); self.reset_spatial(); self.reset_frequency(); self.reset_geometric()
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
    # ========== SPATIAL OPS (WITH EMBOSS & NOISE) ==========
    def _render_spatial(self):
        base = self._get_base_for_render()
        if base is None: return
        self._is_busy = True; self._show_loading()
        ms = self.mean_slider.value(); gs = self.gaussian_slider.value()
        sh = self.sharpen_slider.value() / 100.0; edge = self.edge_on
        emboss = self.emboss_on  # ADDED
        median = self.median_on  # ADDED
        def task():
            arr = pixmap_to_numpy(base)
            if ms != 3: arr = sf.apply_mean_blur(arr, ms)
            if gs != 3: arr = sf.apply_gaussian_blur(arr, gs)
            if abs(sh - 0.5) > 1e-6:
                sharp = sf.apply_sharpen(arr).astype(np.float64); orig = arr.astype(np.float64)
                arr = np.clip(orig + sh * (sharp - orig), 0, 255).astype(np.uint8)
            if edge: arr = sf.apply_edge_detection(arr)
            if emboss: arr = sf.apply_emboss(arr)  # ADDED
            if median: arr = sf.remove_noise(arr, method="median", kernel_size=3)  # ADDED
            return arr
        w = DSPWorker(task, "spatial")
        w.signals.timed.connect(self._on_op_time)
        w.signals.finished.connect(lambda arr: self._on_spatial_render_done(arr, ms, gs, sh, edge, emboss, median))
        w.signals.error.connect(lambda e: (QMessageBox.critical(self, "Error", e), self._hide_loading(), self._set_not_busy()))
        self._workers.append(w); self.threadpool.start(w)
    def _on_spatial_render_done(self, arr, ms, gs, sh, edge, emboss=False, median=False):
        self._set_not_busy(); self._hide_loading()
        if arr is None: return
        parts = []
        if ms != 3: parts.append(f"Mean Blur (k={ms})")
        if gs != 3: parts.append(f"Gaussian (k={gs})")
        if abs(sh - 0.5) > 1e-6: parts.append(f"Sharpen ({int(sh*100)}%)")
        if edge: parts.append("Edge Detection")
        if emboss: parts.append("Emboss")  # ADDED
        if median: parts.append("Median Denoise")  # ADDED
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
        c, self.mean_slider, self.mean_label, self.mean_upd = self.make_slider_row(3, 11, 3, step=2, tip="Average each pixel with its neighbours: a bigger kernel blurs more"); f.addRow("Mean Blur (k):", c)
        c, self.gaussian_slider, self.gaussian_label, self.gaussian_upd = self.make_slider_row(3, 11, 3, step=2, tip="Blur with Gaussian weights: softer than a mean blur, keeps edges less smeared"); f.addRow("Gaussian (k):", c)
        lay.addLayout(f); lay.addSpacing(12)
        lay.addWidget(QLabel("<b style='color:#22c55e;font-size:18px;'>Sharpening & Detail Enhancement</b>"))
        sf_ = QFormLayout()
        c, self.sharpen_slider, self.sharpen_label, self.sharpen_upd = self.make_slider_row(0, 100, 50, suffix="%", tip="How much of the sharpening kernel is added on top of the original"); sf_.addRow("Strength:", c)
        lay.addLayout(sf_); lay.addSpacing(12)
        bl = QHBoxLayout(); bl.setSpacing(10)
        self.edge_btn = QPushButton("Edge Detection"); self.edge_btn.setToolTip("Show edges using the Sobel gradient magnitude"); self.edge_btn.setCheckable(True); self.edge_btn.setStyleSheet(ACTION_BTN_STYLE); self.edge_btn.clicked.connect(self.toggle_edge); bl.addWidget(self.edge_btn)
        self.emboss_btn = QPushButton("Emboss Effect"); self.emboss_btn.setToolTip("Give the image a raised, relief look"); self.emboss_btn.setCheckable(True); self.emboss_btn.setStyleSheet(ACTION_BTN_STYLE); self.emboss_btn.clicked.connect(self.toggle_emboss); bl.addWidget(self.emboss_btn)  # FIXED: was "coming soon"
        lay.addLayout(bl); lay.addSpacing(10)
        self.median_btn = QPushButton("Noise Removal (Median)"); self.median_btn.setToolTip("Clear salt-and-pepper noise with a median filter"); self.median_btn.setCheckable(True); self.median_btn.setStyleSheet(ACTION_BTN_STYLE); self.median_btn.clicked.connect(self.toggle_median); lay.addWidget(self.median_btn)  # FIXED: was "coming soon"
        lay.addSpacing(12)
        r = QPushButton("Reset"); r.setStyleSheet("background-color:#ef4444;border:1px solid #f87171;border-radius:6px;color:white;font-weight:bold;padding:8px 9px;font-size:14px;")
        r.setToolTip("Reset the controls on this page and drop the preview")
        r.clicked.connect(self.reset_current_session); lay.addWidget(r)
        self.apply_spatial_btn = QPushButton("Apply Spatial Filter"); self.apply_spatial_btn.setToolTip("Commit the preview to the history"); self.apply_spatial_btn.setStyleSheet(self.BTN_PRIMARY_STYLE)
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
        self.emboss_on = False  # ADDED
        self.median_on = False  # ADDED
        if hasattr(self, 'edge_btn'):
            self.edge_btn.setChecked(False)
        if hasattr(self, 'emboss_btn'):  # ADDED
            self.emboss_btn.setChecked(False)
        if hasattr(self, 'median_btn'):  # ADDED
            self.median_btn.setChecked(False)
        self.apply_spatial_btn.setEnabled(False); self.apply_spatial_btn.setStyleSheet(self.BTN_PRIMARY_STYLE)
    def toggle_edge(self):
        self.edge_on = not self.edge_on
        if hasattr(self, 'edge_btn'):
            self.edge_btn.setChecked(self.edge_on)
        self._schedule('spatial', 'edge')
    def toggle_emboss(self):  # ADDED
        self.emboss_on = not self.emboss_on
        if hasattr(self, 'emboss_btn'):
            self.emboss_btn.setChecked(self.emboss_on)
        self._schedule('spatial', 'emboss')
    def toggle_median(self):  # ADDED
        self.median_on = not self.median_on
        if hasattr(self, 'median_btn'):
            self.median_btn.setChecked(self.median_on)
        self._schedule('spatial', 'median')
    # ========== FREQUENCY OPS ==========
    def _frequency_name(self, filter_type, kind, cutoff, order):
        name = f"{'Low Pass' if filter_type == 'low' else 'High Pass'} ({kind.capitalize()}, cutoff={cutoff}"
        if kind == 'butterworth':
            name += f", order={order}"
        return name + ")"
    def _render_frequency(self):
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
                return fd.apply_low_pass_preview(arr, cutoff, kind=kind, order=order)
            return fd.apply_high_pass_preview(arr, cutoff, kind=kind, order=order)
        w = DSPWorker(task, "frequency")
        w.signals.timed.connect(self._on_op_time)
        w.signals.finished.connect(lambda arr: self._on_freq_render_done(arr, filter_type, kind, cutoff, order))
        w.signals.error.connect(lambda e: (QMessageBox.critical(self, "Error", str(e)), self._hide_loading(), self._set_not_busy()))
        self._workers.append(w); self.threadpool.start(w)
    def _on_freq_render_done(self, arr, filter_type, kind, cutoff, order):
        self._set_not_busy(); self._hide_loading()
        if arr is None: return
        pm = numpy_to_pixmap(arr)
        base = self._get_base_for_render()
        if base is not None and pm.size() != base.size():
            pm = pm.scaled(base.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        if self.short_term_history and self.short_term_history[-1][1].startswith(("Low Pass", "High Pass")):
            self.short_term_history.pop()
        self._add_to_short_term(self._frequency_name(filter_type, kind, cutoff, order), pm)
        self.apply_freq_btn.setEnabled(True); self.apply_freq_btn.setStyleSheet(self.BTN_APPLY_GREEN)
    def commit_frequency_filter(self):
        if not self.short_term_history or self.current_operation_type != 'frequency':
            self.show_toast("Warning: Apply a filter first")
            return
        base = self._get_base_for_render()
        if base is None or self._is_busy: return
        cutoff = self.freq_cutoff_slider.value()
        kind = self.freq_filter_kind
        order = self.freq_order_spin.value()
        filter_type = self.freq_filter_type
        self._is_busy = True; self._show_loading()
        def task():
            arr = pixmap_to_numpy(base)
            if filter_type == 'low':
                return fd.apply_low_pass(arr, cutoff, kind=kind, order=order)
            return fd.apply_high_pass(arr, cutoff, kind=kind, order=order)
        w = DSPWorker(task, "frequency")
        w.signals.timed.connect(self._on_op_time)
        w.signals.finished.connect(lambda arr: self._on_frequency_applied(arr, filter_type, kind, cutoff, order))
        w.signals.error.connect(lambda e: (QMessageBox.critical(self, "Error", str(e)), self._hide_loading(), self._set_not_busy()))
        self._workers.append(w); self.threadpool.start(w)
    def _on_frequency_applied(self, arr, filter_type, kind, cutoff, order):
        self._set_not_busy(); self._hide_loading()
        if arr is None: return
        self.short_term_history = []
        self._add_to_short_term(self._frequency_name(filter_type, kind, cutoff, order), numpy_to_pixmap(arr))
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
            return magnitude_spectrum_views(arr)
        w = DSPWorker(task, "spectrum")
        w.signals.timed.connect(self._on_op_time)
        w.signals.finished.connect(self._on_spectrum_done)
        w.signals.error.connect(lambda e: (QMessageBox.critical(self, "Error", str(e)), self._hide_loading(), self._set_not_busy()))
        self._workers.append(w); self.threadpool.start(w)
    def _on_spectrum_done(self, views):
        self._set_not_busy(); self._hide_loading()
        if views is None: return
        linear, log_view = views
        self.spectrum_viewer = SpectrumViewerWindow(numpy_to_pixmap(linear), numpy_to_pixmap(log_view), "Magnitude Spectrum", self)
        self.spectrum_viewer.exec()
    def create_frequency_page(self):
        p = QWidget(); lay = QVBoxLayout(p); lay.setContentsMargins(16, 16, 16, 16); lay.setSpacing(16)
        lay.addWidget(QLabel("<b style='color:#22c55e;font-size:18px;'>Filter Type</b>"))
        type_row = QHBoxLayout(); type_row.setSpacing(8)
        self.freq_low_btn = QPushButton("Low Pass"); self.freq_low_btn.setToolTip("Keep the low frequencies: smooths the image and removes fine detail"); self.freq_low_btn.setCheckable(True); self.freq_low_btn.setChecked(True)
        self.freq_low_btn.setStyleSheet(TOGGLE_BTN_STYLE); self.freq_low_btn.clicked.connect(lambda: self._set_freq_type('low'))
        self.freq_high_btn = QPushButton("High Pass"); self.freq_high_btn.setToolTip("Keep the high frequencies: keeps edges and drops the flat areas"); self.freq_high_btn.setCheckable(True)
        self.freq_high_btn.setStyleSheet(TOGGLE_BTN_STYLE); self.freq_high_btn.clicked.connect(lambda: self._set_freq_type('high'))
        type_row.addWidget(self.freq_low_btn); type_row.addWidget(self.freq_high_btn)
        lay.addLayout(type_row); lay.addSpacing(16)
        lay.addWidget(QLabel("<b style='color:#22c55e;font-size:18px;'>Filter Kind</b>"))
        kind_row = QHBoxLayout(); kind_row.setSpacing(8)
        self.freq_gaussian_btn = QPushButton("Gaussian"); self.freq_gaussian_btn.setToolTip("Smooth mask edge: a gentle roll-off with no ringing"); self.freq_gaussian_btn.setCheckable(True); self.freq_gaussian_btn.setChecked(True)
        self.freq_gaussian_btn.setStyleSheet(TOGGLE_BTN_STYLE); self.freq_gaussian_btn.clicked.connect(lambda: self._set_freq_kind('gaussian'))
        self.freq_butterworth_btn = QPushButton("Butterworth"); self.freq_butterworth_btn.setToolTip("Adjustable roll-off: the order sets how sharp the cut is"); self.freq_butterworth_btn.setCheckable(True)
        self.freq_butterworth_btn.setStyleSheet(TOGGLE_BTN_STYLE); self.freq_butterworth_btn.clicked.connect(lambda: self._set_freq_kind('butterworth'))
        self.freq_ideal_btn = QPushButton("Ideal"); self.freq_ideal_btn.setToolTip("Hard circular cut-off: the sharpest edge, but it can ring"); self.freq_ideal_btn.setCheckable(True)
        self.freq_ideal_btn.setStyleSheet(TOGGLE_BTN_STYLE); self.freq_ideal_btn.clicked.connect(lambda: self._set_freq_kind('ideal'))
        kind_row.addWidget(self.freq_gaussian_btn); kind_row.addWidget(self.freq_butterworth_btn); kind_row.addWidget(self.freq_ideal_btn)
        lay.addLayout(kind_row); lay.addSpacing(16)
        lay.addWidget(QLabel("<b style='color:#22c55e;font-size:18px;'>Parameters</b>"))
        f = QFormLayout()
        c, self.freq_cutoff_slider, self.freq_cutoff_label, self.freq_cutoff_upd = self.make_slider_row(10, 200, 50, tip="Radius of the mask circle: a small radius keeps only the centre of the spectrum"); f.addRow("Cutoff Radius:", c)
        self.freq_cutoff_slider.valueChanged.connect(lambda _v: self._schedule('frequency', 'cutoff'))
        lay.addLayout(f); lay.addSpacing(8)
        self.freq_order_row = QWidget()
        of = QFormLayout(self.freq_order_row); of.setContentsMargins(0, 0, 0, 0)
        self.freq_order_spin = QSpinBox(); self.freq_order_spin.setRange(1, 10); self.freq_order_spin.setValue(2)
        self.freq_order_spin.setToolTip("Steepness of the Butterworth roll-off: higher is closer to an ideal filter")
        self.freq_order_spin.valueChanged.connect(lambda _v: self._schedule('frequency', 'order'))
        of.addRow("Order (Butterworth):", self.freq_order_spin)
        lay.addWidget(self.freq_order_row)
        self._update_freq_order_visibility()
        lay.addSpacing(16)
        bl = QHBoxLayout()
        spec_btn = QPushButton("Show Spectrum"); spec_btn.setToolTip("Open the magnitude spectrum of the current image, linear or log scaled"); spec_btn.setStyleSheet(ACTION_BTN_STYLE); spec_btn.clicked.connect(self.show_magnitude_spectrum); bl.addWidget(spec_btn)
        lay.addLayout(bl); lay.addSpacing(16)
        r = QPushButton("Reset"); r.setStyleSheet("background-color:#ef4444;border:1px solid #f87171;border-radius:6px;color:white;font-weight:bold;padding:8px 9px;font-size:14px;")
        r.setToolTip("Reset the controls on this page and drop the preview")
        r.clicked.connect(self.reset_current_session); lay.addWidget(r)
        self.apply_freq_btn = QPushButton("Apply Frequency Filter"); self.apply_freq_btn.setToolTip("Run the filter at full resolution and commit it to the history"); self.apply_freq_btn.setStyleSheet(self.BTN_PRIMARY_STYLE)
        self.apply_freq_btn.setEnabled(False); self.apply_freq_btn.clicked.connect(self.commit_frequency_filter); lay.addWidget(self.apply_freq_btn)
        lay.addStretch()
        return p
    def _set_freq_type(self, t):
        self.freq_filter_type = t
        self.freq_low_btn.setChecked(t == 'low')
        self.freq_high_btn.setChecked(t == 'high')
        self._schedule('frequency', 'type')
    def _set_freq_kind(self, k):
        self.freq_filter_kind = k
        self.freq_gaussian_btn.setChecked(k == 'gaussian')
        self.freq_butterworth_btn.setChecked(k == 'butterworth')
        self.freq_ideal_btn.setChecked(k == 'ideal')
        self._update_freq_order_visibility()
        self._schedule('frequency', 'kind')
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
    def settings_group(self, title):
        box = QFrame(); box.setObjectName("settingsGroup"); box.setStyleSheet(GROUP_STYLE)
        bl = QVBoxLayout(box); bl.setContentsMargins(12, 10, 12, 12); bl.setSpacing(8)
        if title:
            bl.addWidget(QLabel(f"<b style='color:#22c55e;font-size:15px;font-weight:bold;'>{title}</b>"))
        return box, bl
    def show_histogram(self):
        if self.original_pixmap is None:
            self.show_toast("Warning: Open an image first"); return
        base = self._get_base_for_render()
        counts = hp.histogram(numpy_to_list(pixmap_to_numpy(base)))
        dialog = QDialog(self); dialog.setWindowTitle("Image Histogram"); dialog.setStyleSheet(DARK_THEME)
        layout = QVBoxLayout(dialog)
        heading = QLabel("Grayscale Intensity Histogram (0-255)")
        heading.setStyleSheet("color:#22c55e;font-size:17px;font-weight:bold;")
        layout.addWidget(heading); layout.addWidget(HistogramPlot(counts, dialog))
        close = QPushButton("Close"); close.clicked.connect(dialog.accept); layout.addWidget(close, alignment=Qt.AlignmentFlag.AlignCenter)
        dialog.resize(780, 500); dialog.exec()
    def apply_histogram_operation(self, operation, name):
        if self.original_pixmap is None:
            self.show_toast("Warning: Open an image first"); return
        if self._is_busy: return
        base = self._get_base_for_render()
        self._is_busy = True; self._show_loading()
        def task():
            image = numpy_to_list(pixmap_to_numpy(base))
            result = operation(image)
            return list_to_numpy(result)
        worker = DSPWorker(task, "histogram")
        worker.signals.timed.connect(self._on_op_time)
        worker.signals.finished.connect(lambda arr: self._on_histogram_done(arr, name))
        worker.signals.error.connect(lambda e: (QMessageBox.critical(self, "Histogram Error", str(e)), self._hide_loading(), self._set_not_busy()))
        self._workers.append(worker); self.threadpool.start(worker)
    def _on_histogram_done(self, arr, name):
        self._set_not_busy(); self._hide_loading()
        if arr is None: return
        self._add_to_short_term(name, numpy_to_pixmap(arr))
        if hasattr(self, "apply_histogram_btn"):
            self.apply_histogram_btn.setEnabled(True)
            self.apply_histogram_btn.setStyleSheet(self.BTN_APPLY_GREEN)
    def auto_stretch_preview(self):
        if self.original_pixmap is None:
            self.show_toast("Warning: Open an image first"); return
        if self._is_busy: return
        base = self._get_base_for_render()
        if base is None: return
        image = numpy_to_list(pixmap_to_numpy(base))
        low, high = hp.auto_stretch_limits(image, 1.0, 99.0)
        self.min_thresh_slider.blockSignals(True)
        self.max_thresh_slider.blockSignals(True)
        self.min_thresh_slider.setValue(low)
        self.max_thresh_slider.setValue(high)
        self.min_val_label.setText(str(low))
        self.max_val_label.setText(str(high))
        self.min_thresh_slider.blockSignals(False)
        self.max_thresh_slider.blockSignals(False)
        self.apply_histogram_operation(
            lambda arr: hp.contrast_stretch(arr, low, high),
            f"Auto Contrast Stretch ({low}-{high})"
        )
    def commit_histogram(self):
        if not self.short_term_history or self.current_operation_type != "histogram":
            self.show_toast("Warning: Apply a histogram operation first"); return
        self._commit_short_to_long()
        self.reset_histogram()
        self.show_toast("Histogram operation applied successfully")
        self.back_to_menu()
    # ========== HISTOGRAM OPS ==========
    def create_histogram_page(self):
        p = QWidget(); lay = QVBoxLayout(p); lay.setContentsMargins(16, 16, 16, 16); lay.setSpacing(14)
        box, bl = self.settings_group("Histogram Visualization")
        sh = QPushButton("Show Histogram"); sh.setToolTip("Show the current image grayscale intensity distribution from 0 to 255"); sh.setStyleSheet(ACTION_BTN_STYLE); sh.clicked.connect(self.show_histogram); bl.addWidget(sh)
        lay.addWidget(box)
        box, bl = self.settings_group("Histogram Equalization")
        eq = QPushButton("Equalize Histogram"); eq.setToolTip("Improve image contrast by redistributing grayscale intensity values"); eq.setStyleSheet(ACTION_BTN_STYLE); eq.clicked.connect(lambda: self.apply_histogram_operation(hp.equalize, "Histogram Equalization")); bl.addWidget(eq)
        lay.addWidget(box)
        box, bl = self.settings_group("Contrast Stretch")
        self.min_thresh_slider = QSlider(Qt.Orientation.Horizontal); self.min_thresh_slider.setToolTip("Lower end of the brightness range kept by the stretch"); self.min_thresh_slider.setRange(0, 255); self.min_thresh_slider.setValue(0); self.min_thresh_slider.setStyleSheet(SLIDER_STYLE)
        self.max_thresh_slider = QSlider(Qt.Orientation.Horizontal); self.max_thresh_slider.setToolTip("Upper end of the brightness range kept by the stretch"); self.max_thresh_slider.setRange(0, 255); self.max_thresh_slider.setValue(255); self.max_thresh_slider.setStyleSheet(SLIDER_STYLE)
        self.min_val_label = QLabel("0"); self.min_val_label.setStyleSheet("color:#22c55e;font-weight:bold;font-size:16px;"); self.min_val_label.setMinimumWidth(40); self.min_val_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.max_val_label = QLabel("255"); self.max_val_label.setStyleSheet("color:#22c55e;font-weight:bold;font-size:16px;"); self.max_val_label.setMinimumWidth(40); self.max_val_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        def on_min(v):
            self.min_val_label.setText(str(v))
            if v >= self.max_thresh_slider.value():
                new_max = min(255, v + 1)
                self.max_thresh_slider.blockSignals(True)
                self.max_thresh_slider.setValue(new_max)
                self.max_val_label.setText(str(new_max))
                self.max_thresh_slider.blockSignals(False)
        def on_max(v):
            self.max_val_label.setText(str(v))
            if v <= self.min_thresh_slider.value():
                new_min = max(0, v - 1)
                self.min_thresh_slider.blockSignals(True)
                self.min_thresh_slider.setValue(new_min)
                self.min_val_label.setText(str(new_min))
                self.min_thresh_slider.blockSignals(False)
        self.min_thresh_slider.valueChanged.connect(on_min); self.max_thresh_slider.valueChanged.connect(on_max)
        mr = QHBoxLayout(); mr.addWidget(QLabel("Min Threshold:")); mr.addWidget(self.min_thresh_slider); mr.addWidget(self.min_val_label); bl.addLayout(mr)
        xr = QHBoxLayout(); xr.addWidget(QLabel("Max Threshold:")); xr.addWidget(self.max_thresh_slider); xr.addWidget(self.max_val_label); bl.addLayout(xr)
        lay.addWidget(box)
        r = QPushButton("Reset"); r.setStyleSheet(RESET_BTN_STYLE)
        r.setToolTip("Drop every change made so far and go back to the original image")
        r.clicked.connect(self.reset_current_session); lay.addWidget(r)
        b = QPushButton("Preview Stretch"); b.setToolTip("Preview contrast stretching with the selected intensity limits"); b.setStyleSheet(APPLY_BTN_STYLE); b.clicked.connect(lambda: self.apply_histogram_operation(lambda image: hp.contrast_stretch(image, self.min_thresh_slider.value(), self.max_thresh_slider.value()), "Contrast Stretch")); lay.addWidget(b)
        auto = QPushButton("Auto Stretch (1%-99%)"); auto.setToolTip("Choose stretch limits from the image histogram while ignoring the darkest and brightest 1% of pixels"); auto.setStyleSheet(ACTION_BTN_STYLE); auto.clicked.connect(self.auto_stretch_preview); lay.addWidget(auto)
        self.apply_histogram_btn = QPushButton("Apply Histogram Operation"); self.apply_histogram_btn.setStyleSheet(APPLY_BTN_STYLE); self.apply_histogram_btn.setEnabled(False); self.apply_histogram_btn.clicked.connect(self.commit_histogram); lay.addWidget(self.apply_histogram_btn); lay.addStretch(); return p
    def reset_histogram(self):
        self.min_thresh_slider.blockSignals(True); self.max_thresh_slider.blockSignals(True)
        self.min_thresh_slider.setValue(0); self.max_thresh_slider.setValue(255)
        self.min_val_label.setText("0"); self.max_val_label.setText("255")
        self.min_thresh_slider.blockSignals(False); self.max_thresh_slider.blockSignals(False)
    # ========== GEOMETRIC OPS ==========
    def _geometric_name(self, method, angle, scale, tx, ty):
        parts = [f"{method} interp"]
        if angle != 0: parts.append(f"angle={angle}°")
        if scale != 1.0: parts.append(f"scale={scale:.2f}x")
        if tx != 0 or ty != 0: parts.append(f"tx={tx:+d}, ty={ty:+d}")
        return "Geometric (" + ", ".join(parts) + ")"
    def _render_geometric(self):
        base = self._get_base_for_render()
        if base is None: return
        self._is_busy = True; self._show_loading()
        angle = self.rot_spin.value()
        scale = self.scale_spin.value()
        tx = self.x_spin.value()
        ty = self.y_spin.value()
        interp_index = self.geo_interp_combo.currentIndex() if hasattr(self, 'geo_interp_combo') else 1
        method = ['nearest', 'bilinear', 'bicubic'][interp_index]
        method_name = ['Nearest', 'Bilinear', 'Bicubic'][interp_index]
        def task():
            arr = pixmap_to_numpy(base)
            return gt.apply_geometric_transform(arr, angle=angle, scale=scale, tx=tx, ty=ty, method=method)
        w = DSPWorker(task, "geometric")
        w.signals.timed.connect(self._on_op_time)
        w.signals.finished.connect(lambda arr: self._on_geometric_render_done(arr, method_name, angle, scale, tx, ty))
        w.signals.error.connect(lambda e: (QMessageBox.critical(self, "Error", str(e)), self._hide_loading(), self._set_not_busy()))
        self._workers.append(w); self.threadpool.start(w)
    def _on_geometric_render_done(self, arr, method_name, angle, scale, tx, ty):
        self._set_not_busy(); self._hide_loading()
        if arr is None: return
        pm = numpy_to_pixmap(arr)
        if self.short_term_history and self.short_term_history[-1][1].startswith("Geometric ("):
            self.short_term_history.pop()
        self._add_to_short_term(self._geometric_name(method_name, angle, scale, tx, ty), pm)
        if hasattr(self, 'apply_geo_btn'):
            self.apply_geo_btn.setEnabled(True)
            self.apply_geo_btn.setStyleSheet(self.BTN_APPLY_GREEN)
    def apply_geometric_filter(self):
        if not self.short_term_history and self._has_non_default_geometric_state():
            pm = self.canvas.current_image if self.canvas.current_image is not None else self._get_base_for_render()
            if pm is not None:
                self._add_to_short_term("Geometric (default)", pm)
        if not self.short_term_history:
            self.show_toast("Warning: Adjust a parameter first")
            return
        self._commit_short_to_long(); self.reset_geometric()
        self.show_toast("Geometric transformation applied successfully")
        self.back_to_menu()
    def create_geometric_page(self):
        p = QWidget(); lay = QVBoxLayout(p); lay.setContentsMargins(14, 10, 14, 10); lay.setSpacing(10)
        spin_style = "padding:4px 6px;font-size:13px;"
        box, bl = self.settings_group("Interpolation Method")
        self.geo_interp_combo = QComboBox(); self.geo_interp_combo.setToolTip("How new pixels are worked out when the image is rotated or scaled")
        self.geo_interp_combo.addItems(["Nearest Neighbor", "Bilinear", "Bicubic"])
        self.geo_interp_combo.setCurrentIndex(1)  # Default to Bilinear for smoother results
        self.geo_interp_combo.setStyleSheet("QComboBox{background-color:#1e293b;border:1px solid #475569;border-radius:6px;color:#f8fafc;padding:5px 10px;font-size:13px;}QComboBox::drop-down{border:none;width:24px;}QComboBox QAbstractItemView{background-color:#1e293b;color:#f8fafc;selection-background-color:#2563eb;}")
        self.geo_interp_combo.currentIndexChanged.connect(lambda _v: self._schedule('geometric', 'interp'))
        bl.addWidget(self.geo_interp_combo); lay.addWidget(box)
        box, bl = self.settings_group("Rotation")
        rf = QFormLayout(); rf.setVerticalSpacing(4); rf.setContentsMargins(0, 0, 0, 0)
        self.rot_spin = QSpinBox(); self.rot_spin.setToolTip("Angle to rotate the image by, around its centre")
        self.rot_spin.setRange(-360, 360); self.rot_spin.setSuffix(" deg"); self.rot_spin.setValue(0)
        self.rot_spin.setStyleSheet(spin_style)
        self.rot_spin.setKeyboardTracking(False)  # FIXED: wait for user to finish typing
        self.rot_spin.valueChanged.connect(lambda _v: self._schedule('geometric', 'angle', 800))  # FIXED: 800ms debounce
        rf.addRow("Angle:", self.rot_spin); bl.addLayout(rf); lay.addWidget(box)
        box, bl = self.settings_group("Scaling")
        sff = QFormLayout(); sff.setVerticalSpacing(4); sff.setContentsMargins(0, 0, 0, 0)
        self.scale_spin = QDoubleSpinBox(); self.scale_spin.setToolTip("Resize factor: 1.0 keeps the original size, 2.0 doubles it")
        self.scale_spin.setRange(0.1, 5.0); self.scale_spin.setSingleStep(0.1); self.scale_spin.setValue(1.0)
        self.scale_spin.setStyleSheet(spin_style)
        self.scale_spin.setKeyboardTracking(False)  # FIXED
        self.scale_spin.valueChanged.connect(lambda _v: self._schedule('geometric', 'scale', 800))  # FIXED
        sff.addRow("Factor:", self.scale_spin); bl.addLayout(sff); lay.addWidget(box)
        box, bl = self.settings_group("Translation")
        tf = QFormLayout(); tf.setVerticalSpacing(4); tf.setContentsMargins(0, 0, 0, 0)
        self.x_spin = QSpinBox(); self.x_spin.setToolTip("Move the image left or right by this many pixels")
        self.x_spin.setRange(-500, 500); self.x_spin.setSuffix(" px"); self.x_spin.setStyleSheet(spin_style)
        self.x_spin.setKeyboardTracking(False)  # FIXED
        self.x_spin.valueChanged.connect(lambda _v: self._schedule('geometric', 'tx', 800))  # FIXED
        self.y_spin = QSpinBox(); self.y_spin.setToolTip("Move the image up or down by this many pixels")
        self.y_spin.setRange(-500, 500); self.y_spin.setSuffix(" px"); self.y_spin.setStyleSheet(spin_style)
        self.y_spin.setKeyboardTracking(False)  # FIXED
        self.y_spin.valueChanged.connect(lambda _v: self._schedule('geometric', 'ty', 800))  # FIXED
        tf.addRow("X Offset:", self.x_spin)
        tf.addRow("Y Offset:", self.y_spin); bl.addLayout(tf); lay.addWidget(box)
        r = QPushButton("Reset")
        r.setStyleSheet(RESET_BTN_STYLE)
        r.setToolTip("Drop every change made so far and go back to the original image")
        r.clicked.connect(self.reset_current_session); lay.addWidget(r)
        self.apply_geo_btn = QPushButton("Apply Transformation")
        self.apply_geo_btn.setToolTip("Commit the preview to the history")
        self.apply_geo_btn.setStyleSheet(self.BTN_PRIMARY_STYLE)
        self.apply_geo_btn.setEnabled(False); self.apply_geo_btn.clicked.connect(self.apply_geometric_filter); lay.addWidget(self.apply_geo_btn)
        lay.addStretch(); return p
    def reset_geometric(self):
        if hasattr(self, 'geo_interp_combo'):
            self.geo_interp_combo.blockSignals(True)
            self.geo_interp_combo.setCurrentIndex(1)
            self.geo_interp_combo.blockSignals(False)
        if hasattr(self, 'rot_spin'):
            self.rot_spin.blockSignals(True); self.scale_spin.blockSignals(True)
            self.x_spin.blockSignals(True); self.y_spin.blockSignals(True)
            self.rot_spin.setValue(0); self.scale_spin.setValue(1.0)
            self.x_spin.setValue(0); self.y_spin.setValue(0)
            self.rot_spin.blockSignals(False); self.scale_spin.blockSignals(False)
            self.x_spin.blockSignals(False); self.y_spin.blockSignals(False)
        if hasattr(self, 'apply_geo_btn'):
            self.apply_geo_btn.setEnabled(False)
            self.apply_geo_btn.setStyleSheet(self.BTN_PRIMARY_STYLE)
if __name__ == "__main__":
    app = QApplication(sys.argv)
    logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo.png")
    if os.path.exists(logo_path):
        app.setWindowIcon(QIcon(logo_path))
    window = MainWindow()
    window.sound_board = SoundBoard(window)
    window.sound_board.preload("click")
    window.showMaximized()
    QTimer.singleShot(0, lambda: window.sound_board.play("startup"))
    sys.exit(app.exec())
