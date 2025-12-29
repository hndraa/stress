import sys
import joblib
import numpy as np
import os
from PyQt5.QtWidgets import (
    QApplication, QWidget, QPushButton, QLabel, QVBoxLayout,
    QStackedWidget, QLineEdit, QSlider, QMessageBox, QGridLayout, QHBoxLayout,
    QFrame, QProgressBar, QSizePolicy, QSpacerItem, QScrollArea, QGraphicsDropShadowEffect, QRadioButton, QButtonGroup
)
from PyQt5.QtCore import Qt, QSize, QRectF
from PyQt5.QtGui import QFont, QIntValidator, QColor, QPainter
import json

def make_radio_group(options, parent_layout):
    """grup radio button secara horzntl"""
    group_box = QFrame()
    layout = QHBoxLayout()
    layout.setContentsMargins(0, 5, 0, 5)
    layout.setSpacing(15)
    
    group = QButtonGroup(group_box)
    buttons = []
    
    for i, text in enumerate(options):
        rb = QRadioButton(text)
        rb.setStyleSheet("""
            QRadioButton { color: #cfe8ff; font-size: 12px; spacing: 5px; }
            QRadioButton::indicator { width: 18px; height: 18px; border-radius: 9px; border: 2px solid #6a11cb; }
            QRadioButton::indicator:checked { background-color: #2575fc; border: 2px solid #ffffff; }
        """)
        layout.addWidget(rb)
        group.addButton(rb, i)
        buttons.append(rb)
    
    group_box.setLayout(layout)
    parent_layout.addWidget(group_box)
    return group, group_box, buttons

def strip_emoji(s: str) -> str:
    return ''.join(ch for ch in s if ord(ch) < 128)

def sanitize_emojis_in_widget(widget):
    try:
        for lbl in widget.findChildren(QLabel):
            t = lbl.text()
            if t and any(ord(ch) >= 128 for ch in t):
                lbl.setText(strip_emoji(t))
        for btn in widget.findChildren(QPushButton):
            t = btn.text()
            if t and any(ord(ch) >= 128 for ch in t):
                btn.setText(strip_emoji(t))

        for btn in widget.findChildren(QPushButton):
            txt = strip_emoji(btn.text()).strip().lower()
            if txt.startswith("lihat model") or "lihat model" in txt:
                btn.setText(strip_emoji(btn.text()))
            if "kembali ke menu" in txt or txt.startswith("kembali"):
                btn.setText(strip_emoji(btn.text()))
    except Exception:
        pass


# ============================================================
# Fungsi Prediksi Umum
# ============================================================

def load_model(path):
    return joblib.load(path)

def predict_with_all_models(models, x):
    results = {}
    for name, model in models.items():
        pred = model.predict(x)[0]
        proba = None
        try:
            if hasattr(model, "predict_proba"):
                probs = model.predict_proba(x)[0]
                proba = float(probs[pred])
            else:
                proba = 1.0
        except Exception:
            proba = 1.0
        results[name] = {"pred": int(pred), "proba": proba}
    return results

class NeonButton(QPushButton):
    def __init__(self, text=""):
        super().__init__(text)
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet("""
            QPushButton{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 #6a11cb, stop:1 #2575fc);
                color: white;
                border-radius: 12px;
                padding: 10px 14px;
                font-weight: 600;
                font-size: 13px;
            }
            QPushButton:hover{
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 #7b2ff7, stop:1 #1e90ff);
            }
            QPushButton:disabled{
                opacity: 0.6;
            }
        """)

def apply_shadow(widget, blur=20, x_offset=0, y_offset=8, color=QColor(0,0,0,120)):
    effect = QGraphicsDropShadowEffect()
    effect.setBlurRadius(blur)
    effect.setOffset(x_offset, y_offset)
    effect.setColor(color)
    widget.setGraphicsEffect(effect)


def apply_glow(widget, color=QColor(118,255,210,180), blur=18, x_offset=0, y_offset=0):
    try:
        glow = QGraphicsDropShadowEffect()
        glow.setBlurRadius(blur)
        glow.setOffset(x_offset, y_offset)
        glow.setColor(color)
        widget.setGraphicsEffect(glow)
    except Exception:
        pass


def make_help_panel(title, text, width=360, on_close=None):
    frame = QFrame()
    frame.setObjectName("helpPanel")
    frame.setFixedWidth(width)
    layout = QVBoxLayout()
    layout.setContentsMargins(14,14,14,14)
    layout.setSpacing(8)

    header = QHBoxLayout()
    lbl_title = QLabel(title)
    lbl_title.setFont(QFont("Segoe UI", 12, QFont.Bold))
    lbl_title.setStyleSheet("color: #e6f0ff;")
    header.addWidget(lbl_title)
    header.addStretch()
    layout.addLayout(header)
    # subtle separator
    sep = QFrame()
    sep.setFixedHeight(1)
    sep.setStyleSheet("background: rgba(255,255,255,0.04); border: none;")
    layout.addWidget(sep)
    # content area (scrollable)
    content = QLabel(text)
    content.setWordWrap(True)
    content.setStyleSheet("color: #cfe8ff; font-size: 12px; line-height: 1.4;")

    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setStyleSheet("""
        QScrollArea{ border: none; }
        QScrollBar:vertical{ background: transparent; width: 10px; margin: 6px 0 6px 0; }
        QScrollBar::handle:vertical{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #6a11cb, stop:1 #2575fc); border-radius:5px; min-height:20px; }
        QScrollBar::add-line, QScrollBar::sub-line { height: 0px; }
    """)

    inner = QWidget()
    v = QVBoxLayout()
    v.addWidget(content)
    v.addStretch()
    inner.setLayout(v)
    scroll.setWidget(inner)

    layout.addWidget(scroll)
    frame.setLayout(layout)
    apply_shadow(frame, blur=20, y_offset=8, color=QColor(24, 28, 60, 160))
    frame.hide()
    return frame

def make_info_panel(title, content_widget, min_height=140):
    frm = QFrame()
    frm.setObjectName('infoPanel')
    frm.setStyleSheet("""
        #infoPanel{ background: rgba(255,255,255,0.015); border-radius:10px; }
    """)
    layout = QVBoxLayout()
    layout.setContentsMargins(12,12,12,12)
    layout.setSpacing(8)
    # Header
    header = QLabel(title)
    header.setFont(QFont("Segoe UI", 11, QFont.DemiBold))
    header.setStyleSheet("color: #e6f0ff; font-weight:700;")
    layout.addWidget(header)
    # divider
    sep = QFrame()
    sep.setFixedHeight(1)
    sep.setStyleSheet("background: rgba(255,255,255,0.04); border: none;")
    layout.addWidget(sep)
    # Scrollable content area
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff) 
    scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    scroll.setStyleSheet("QScrollArea{ border: none; } QScrollBar:vertical{ background: transparent; width: 8px; } QScrollBar::handle:vertical{ background: rgba(255,255,255,0.12); border-radius:4px; }")

    inner = QWidget()
    v = QVBoxLayout()
    v.setContentsMargins(0,0,0,0)
    v.setSpacing(6)

    content_widget.setStyleSheet("color: #cfe8ff; font-size:13px; line-height:1.6;")
    content_widget.setWordWrap(True)

    v.addWidget(content_widget)
    v.addStretch()
    inner.setLayout(v)
    scroll.setWidget(inner)
    scroll.setMinimumHeight(min_height)

    layout.addWidget(scroll)
    frm.setLayout(layout)
    apply_shadow(frm, blur=12, y_offset=6)
    return frm


# ============================================================
# Gauge / Widget Speedometer
# ============================================================

class GaugeWidget(QWidget):
    def __init__(self, diameter=240, parent=None):
        super().__init__(parent)

        self._pref_diameter = diameter
        self.setMinimumSize(diameter, int(diameter * 0.55))
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        if self.minimumWidth() < 240:
            self.setMinimumSize(260, int(260 * 0.55))
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setStyleSheet("background: transparent;")

        self._value = 0.0
        self._target = 0.0
        self._timer = None
        self._step = 1.5
        self._bg_color = QColor(0, 0, 0, 0)
        self._fg_gradient = (QColor(106, 17, 203), QColor(37, 117, 252))

        self._label = QLabel(self)
        self._label.setAlignment(Qt.AlignCenter)
        self._label.setStyleSheet("color: #ffffff;")
        apply_shadow(self._label, blur=12, y_offset=2, color=QColor(0,0,0,200))
        self._update_label_geometry()

    def sizeHint(self):
        return QSize(self._pref_diameter, int(self._pref_diameter * 0.55))

    def _update_label_geometry(self):
        w = self.width()
        h = self.height()
        lbl_h = int(h * 0.18)  
        lbl_y = int(h * 0.32) if h > 80 else int(h * 0.28)
        self._label.setGeometry(0, max(0, min(h - lbl_h - 4, lbl_y)), w, lbl_h)
        font_size = max(10, int(h * 0.14))
        f = QFont("Segoe UI", font_size, QFont.DemiBold)
        self._label.setFont(f)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._update_label_geometry()

    def set_target(self, percent: float):
        percent = max(0.0, min(100.0, float(percent)))
        self._target = percent
        if self._timer is None:
            from PyQt5.QtCore import QTimer
            self._timer = QTimer(self)
            self._timer.timeout.connect(self._animate_step)
            self._timer.start(12)

    def _animate_step(self):
        if abs(self._value - self._target) < 0.5:
            self._value = self._target
            if self._timer is not None:
                self._timer.stop()
                self._timer = None
        else:
            if self._value < self._target:
                self._value = min(self._target, self._value + self._step)
            else:
                self._value = max(self._target, self._value - self._step)
        self._label.setText(f"{int(round(self._value))}%")
        self.update()

    def paintEvent(self, event):
        import math
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        rect = self.rect()

        cx = rect.center().x()
        cy = rect.bottom() - 6
        radius = min(rect.width(), rect.height() * 2) / 2 - 10

        track_pen = painter.pen()
        track_pen.setWidth(int(max(8, rect.height() * 0.12)))
        track_pen.setCapStyle(Qt.RoundCap)
        track_pen.setColor(QColor(50, 58, 76))
        painter.setPen(track_pen)
        arc_rect = QRectF(cx - radius, cy - radius, radius * 2, radius * 2)
        start_angle = 180 * 16
        span_angle = -180 * 16
        painter.drawArc(arc_rect, start_angle, span_angle)

        t = max(0.0, min(1.0, self._value / 100.0))
        left = self._fg_gradient[0]
        right = self._fg_gradient[1]
        lerp = lambda a, b, f: int(a + (b - a) * f)
        color = QColor(lerp(left.red(), right.red(), t), lerp(left.green(), right.green(), t), lerp(left.blue(), right.blue(), t))
        fg_pen = painter.pen()
        fg_pen.setWidth(int(max(8, rect.height() * 0.12)))
        fg_pen.setCapStyle(Qt.RoundCap)
        fg_pen.setColor(color)
        painter.setPen(fg_pen)
        draw_span = int(span_angle * t)
        painter.drawArc(arc_rect, start_angle, draw_span)

        tick_pen = painter.pen()
        tick_pen.setWidth(2)
        tick_pen.setColor(QColor(120, 130, 150))
        painter.setPen(tick_pen)
        for ang in range(0, 181, 10):
            a = math.radians(180 - ang)
            x1 = cx + math.cos(a) * (radius - rect.height() * 0.06)
            y1 = cy - math.sin(a) * (radius - rect.height() * 0.06)
            x2 = cx + math.cos(a) * (radius - rect.height() * 0.11)
            y2 = cy - math.sin(a) * (radius - rect.height() * 0.11)
            painter.drawLine(int(x1), int(y1), int(x2), int(y2))

        needle_angle = math.radians(180 - t * 180.0)
        nx = cx + math.cos(needle_angle) * (radius - rect.height() * 0.16)
        ny = cy - math.sin(needle_angle) * (radius - rect.height() * 0.16)
        needle_pen = painter.pen()
        needle_pen.setWidth(3)
        needle_pen.setColor(QColor(250, 250, 250))
        painter.setPen(needle_pen)
        painter.drawLine(int(cx), int(cy), int(nx), int(ny))

        painter.setBrush(QColor(250,250,250))
        painter.setPen(Qt.NoPen)
        knob_size = int(max(8, rect.height() * 0.08))
        painter.drawEllipse(int(cx - knob_size/2), int(cy - knob_size/2), knob_size, knob_size)

        painter.end()
        painter.setBrush(QColor(230,230,230))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(int(cx-6), int(cy-6), 12, 12)

        painter.end()

# ============================================================
# Halaman Utama
# ============================================================

class MenuUtama(QWidget):
    def __init__(self, switch_page):
        super().__init__()
        self.switch_page = switch_page

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(40,40,40,40)
        main_layout.setSpacing(20)

        title = QLabel("STRESS")
        title.setFont(QFont("Segoe UI", 28, QFont.Bold))
        title.setStyleSheet("color: white;")
        title.setAlignment(Qt.AlignCenter)

        subtitle = QLabel("Analisis dan prediksi tingkat stres dengan praktis")
        subtitle.setFont(QFont("Segoe UI", 11))
        subtitle.setStyleSheet("color: #cfe2ff;")
        subtitle.setAlignment(Qt.AlignCenter)

        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout()
        card_layout.setContentsMargins(24,30,24,24)
        card_layout.setSpacing(16)

        btn1 = NeonButton("Prediksi Jenis Stress")
        btn1.clicked.connect(lambda: self.switch_page(1))
        btn2 = NeonButton("Prediksi Level Stress")

        btn2.clicked.connect(lambda: self.switch_page(2))

        card_layout.addWidget(btn1)
        card_layout.addWidget(btn2)
        card.setLayout(card_layout)
        apply_shadow(card, blur=30, y_offset=10)

        header_bar = QHBoxLayout()
        header_bar.addStretch()
        self.btnHelp = QPushButton("?")
        self.btnHelp.setFixedSize(36,36)
        self.btnHelp.setStyleSheet("""
            QPushButton{ background: rgba(255,255,255,0.06); color: #e6f0ff; border-radius: 18px; font-weight: 700; }
            QPushButton:hover{ background: rgba(255,255,255,0.10); }
        """)
        self.btnHelp.clicked.connect(self.toggle_help)
        header_bar.addWidget(self.btnHelp)

        main_layout.addLayout(header_bar)
        main_layout.addStretch()
        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)
        main_layout.addSpacing(10)
        main_layout.addWidget(card)
        main_layout.addStretch()

        left_container = QWidget()
        left_container.setLayout(main_layout)

        help_text = (
            "<b style='font-size: 14px; color: #7fffd4;'>Petunjuk Penggunaan Aplikasi:</b><br><br>"
            
            "<div style='line-height: 1.6; color: #cfe8ff;'>"
            "  <b>1. Prediksi Jenis Stress</b><br>"
            "  Klik tombol ini jika Anda ingin mengidentifikasi apakah stres yang dialami berkategori "
            "  <i style='color: #7fffd4;'>Distress</i>, <i style='color: #7fffd4;'>Eustress</i>, atau normal.<br><br>"
            
            "  <b>2. Prediksi Level Stress</b><br>"
            "  Klik tombol ini untuk mengukur intensitas stres Anda dalam skala numerik "
            "  (Rendah, Sedang, atau Tinggi) berdasarkan parameter fisik dan psikis.<br><br>"
            
            "  <b>3. Navigasi</b><br>"
            "  • Gunakan tombol <b>Lanjut</b> atau <b>Kembali</b> untuk mengisi kuesioner.<br>"
            "  • Klik tombol <b>kembali ke halaman utama</b> untuk membatalkan proses dan kembali ke menu utama.<br>"
            "</div><br>"
            
            "<hr style='border: none; background: rgba(255,255,255,0.1); height: 1px;'><br>"
            "<i style='font-size: 11px; color: #ffd580;'>Tips: Jawablah pertanyaan dengan jujur sesuai kondisi Anda saat ini untuk hasil yang lebih akurat.</i>"
        )
        self.helpPanel = make_help_panel("Petunjuk Menu Utama", help_text, width=360, on_close=lambda: self.set_help_visible(False))

        root = QHBoxLayout()
        root.addWidget(left_container)
        root.addWidget(self.helpPanel)
        self.setLayout(root)

    def set_help_visible(self, visible: bool):
        self.helpPanel.setVisible(visible)
        self.btnHelp.setText("✖" if visible else "?")

    def toggle_help(self):
        self.set_help_visible(not self.helpPanel.isVisible())


# ============================================================
# Halaman Prediksi Dataset 1 - JENIS STRESS
# ============================================================

class PageDataset1(QWidget):
    def __init__(self):
        super().__init__()

        self.scaler = load_model("model/scaler_jenisStress.pkl")
        
        self.models = {
            "SVM": load_model("model/jenisStress_svm.pkl"),
            "RandomForest": load_model("model/jenisStress_rf.pkl"),
            "KNN": load_model("model/jenisStress_knn.pkl"),
            "DecisionTree": load_model("model/jenisStress_dt.pkl")
        }

        # Daftar pertanyaan dengan kategori
        self.questions = [
            ("Jenis Kelamin", "Pilih jenis kelamin Anda:", ["Laki-laki", "Perempuan"]),
            ("Usia", "Berapa usia Anda? (18-21)", ["18", "19", "20", "21", "22+"]),
            ("Stres Emosional", "Apakah Anda baru-baru ini mengalami stres dalam hidup?", 
             ["Tidak sama sekali", "Jarang", "Biasa Saja", "Sering", "Sangat Sering"]),
            ("Stres Emosional", "Apakah Anda memperhatikan detak jantung yang cepat atau berdebar?", 
             ["Tidak Pernah", "Jarang", "Kadang-kadang", "Sering", "Sangat Sering"]),
            ("Stres Emosional", "Apakah Anda menghadapi kecemasan atau ketegangan belakangan ini?", 
             ["Tidak Pernah", "Jarang", "Kadang-kadang", "Sering", "Sangat Sering"]),
            ("Stres Emosional", "Apakah Anda mengalami masalah tidur atau kesulitan untuk tertidur?", 
             ["Tidak sama sekali", "Jarang", "Kadang-kadang", "Sering", "Sangat Sering"]),
            ("Stres Emosional", "Apakah Anda kesulitan berkonsentrasi pada tugas akademik?", 
             ["Tidak sama sekali", "Jarang", "Kadang-kadang", "Sering", "Sangat Sering"]),
            ("Stres Emosional", "Apakah Anda merasa sedih atau mood rendah?", 
             ["Tidak sama sekali", "Jarang", "Biasa Saja", "Sering", "Sangat Sering"]),
            ("Stres Emosional", "Apakah Anda mudah tersinggung?", 
             ["Tidak sama sekali", "Jarang", "Biasa Saja", "Sering", "Sangat Sering"]),
            ("Stres Emosional", "Apakah Anda sering merasa sendirian atau terisolasi?", 
             ["Tidak Pernah", "Jarang", "Kadang-kadang", "Sering", "Sangat Sering"]),
            ("Kesehatan Fisik", "Apakah Anda sering mengalami sakit kepala?", 
             ["Tidak Pernah", "Jarang", "Kadang-kadang", "Sering", "Sangat Sering"]),
            ("Kesehatan Fisik", "Apakah Anda mengalami masalah kesehatan atau penyakit?", 
             ["Tidak mengalami", "ringan", "sedang", "Cukup berat", "Sangat berat"]),
            ("Kesehatan Fisik", "Apakah berat badan Anda mengalami perubahan signifikan?", 
             ["Tidak", "Sangat Kecil", "Sedang", "Cukup besar", "Sangat besar"]),
            ("Stressor Akademik", "Apakah Anda merasa kewalahan dengan beban akademik?", 
             ["Tidak Pernah", "Jarang", "Kadang-kadang", "Sering", "Sangat Sering"]),
            ("Stressor Akademik", "Apakah kompetisi dengan teman sebaya mempengaruhi Anda?", 
             ["Sangat Tidak Setuju", "Tidak Setuju", "Netral", "Setuju", "Sangat Setuju"]),
            ("Stressor Akademik", "Apakah Anda kurang percaya diri dalam performa akademik?", 
             ["Tidak Pernah", "Jarang", "Kadang-kadang", "Sering", "Sangat Sering"]),
            ("Stressor Akademik", "Apakah Anda kurang percaya diri dalam memilih bidang studi?", 
             ["Sangat Tidak Setuju", "Tidak Setuju", "Netral", "Setuju", "Sangat Setuju"]),
            ("Stressor Akademik", "Apakah aktivitas akademik dan ekstrakurikuler saling bertabrakan?", 
             ["Tidak Pernah", "Jarang", "Kadang-kadang", "Sering", "Sangat Sering"]),
            ("Stressor Akademik", "Apakah Anda menghadiri kelas secara teratur?", 
             ["Tidak Pernah", "Jarang", "Kadang-kadang", "Teratur", "Sangat teratur"]),
            ("Stressor Akademik", "Apakah Anda menghadapi kesulitan dengan profesor atau instruktur?", 
             ["Tidak Pernah", "Jarang", "Kadang-kadang", "Sering", "Sangat Sering"]),
            ("Stressor Akademik", "Apakah lingkungan kerja Anda tidak menyenangkan atau penuh stres?", 
             ["Sangat Tidak Setuju", "Tidak Setuju", "Netral", "Setuju", "Sangat Setuju"]),
            ("Stressor Akademik", "Apakah lingkungan asrama atau rumah Anda menyebabkan kesulitan?", 
             ["Sangat Tidak Setuju", "Tidak Setuju", "Netral", "Setuju", "Sangat Setuju"]),
            ("Faktor Sosial", "Apakah hubungan Anda sering menyebabkan stres?", 
             ["Tidak Pernah", "Jarang", "Kadang-kadang", "Sering", "Sangat Sering"]),
            ("Faktor Sosial", "Apakah Anda kesulitan menemukan waktu untuk relaksasi dan rekreasi?", 
             ["Tidak Pernah", "Jarang", "Kadang-kadang", "Sering", "Sangat Sering"]),
        ]

        self.current_question = 0
        self.answers = []

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(24,24,24,24)

        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout()
        card_layout.setSpacing(12)
        card.setLayout(card_layout)
        apply_shadow(card, blur=20, y_offset=8)

        cat_h = QHBoxLayout()
        self.categoryLabel = QLabel("")
        self.categoryLabel.setFont(QFont("Segoe UI", 11, QFont.Bold))
        self.categoryLabel.setStyleSheet("""
            color: #a6e1ff; 
            background: rgba(166, 225, 255, 0.1); 
            padding: 4px 10px; 
            border-radius: 6px;
        """)
        cat_h.addWidget(self.categoryLabel)
        cat_h.addStretch()
        card_layout.addLayout(cat_h)

        # Pertanyaan
        self.questionLabel = QLabel("")
        self.questionLabel.setFont(QFont("Segoe UI", 14))
        self.questionLabel.setStyleSheet("color: white;")
        self.questionLabel.setWordWrap(True)
        card_layout.addWidget(self.questionLabel)

        self.radioLayout = QVBoxLayout()
        card_layout.addLayout(self.radioLayout)
        self.current_radio_group = None

        self.resultPanel = QFrame()
        self.resultPanel.setObjectName("resultPanel")
        self.resultPanel.setStyleSheet("#resultPanel{ background: rgba(255,255,255,0.02); border-radius:12px; border: none; }")

        # Progress bar
        self.progressBar = QProgressBar()
        self.progressBar.setRange(0, len(self.questions))
        self.progressBar.setValue(0)
        self.progressBar.setTextVisible(False)
        self.progressBar.setFixedHeight(8)
        self.progressBar.setStyleSheet("QProgressBar{ background: rgba(255,255,255,0.04); border-radius:4px; } QProgressBar::chunk{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #6a11cb, stop:1 #2575fc); border-radius:4px; }")
        card_layout.addWidget(self.progressBar)

        # Tombol navigasi
        button_layout = QHBoxLayout()
        self.btnBack = NeonButton("← Kembali")
        self.btnBack.clicked.connect(self.back_question)
        self.btnNext = NeonButton("Lanjut →")
        self.btnNext.clicked.connect(self.next_question)

        button_layout.addWidget(self.btnBack)
        button_layout.addWidget(self.btnNext)
        card_layout.addLayout(button_layout)

        # Centered summary header (hidden until results)
        self.summaryHeader = QLabel("")
        self.summaryHeader.setAlignment(Qt.AlignCenter)
        self.summaryHeader.setStyleSheet("font-size:18px; font-weight:700; color: #e6f0ff; margin-top:6px;")
        self.summaryHeader.hide()
        card_layout.addWidget(self.summaryHeader, alignment=Qt.AlignHCenter)

        # ----------------------------------
        # Result panel: 4 sections (gauge, penjelasan, saran, rekomendasi)
        # ----------------------------------
        self.resultPanel = QFrame()
        self.resultPanel.setObjectName("resultPanel")
        self.resultPanel.setStyleSheet("#resultPanel{ background: rgba(255,255,255,0.02); border-radius:12px; border: none;}")
        result_grid = QGridLayout()
        result_grid.setSpacing(12)
        result_grid.setContentsMargins(12,24,12,12)

        # Section 1: Gauge + model info
        self.gauge = GaugeWidget(180)
        self.gaugeModelLabel = QLabel("")
        self.gaugeModelLabel.setAlignment(Qt.AlignCenter)
        self.gaugeModelLabel.setStyleSheet("color: #e6f0ff; font-weight: 700; font-size: 12px;")
        self.btnCycleModels = NeonButton("Lihat Model Lain")
        self.btnCycleModels.setFixedHeight(36)
        self.btnCycleModels.clicked.connect(self._cycle_other_models)

        gauge_v = QVBoxLayout()
        gauge_v.setSpacing(15)
        gauge_v.setContentsMargins(0,0,0,10)
        gauge_v.addWidget(self.gauge, alignment=Qt.AlignCenter)
        self.gaugeModelLabel.setContentsMargins(0, 15, 0, 0) 
        self.gaugeModelLabel.setWordWrap(True)
        gauge_v.addWidget(self.gaugeModelLabel)
        gauge_v.addWidget(self.btnCycleModels)

        gauge_frame = QFrame()
        gauge_frame.setLayout(gauge_v)
        apply_shadow(gauge_frame, blur=16, y_offset=6)

        # Section 2, 3, 4
        self.explainLabel = QLabel("")
        explain_frame = make_info_panel("Penjelasan & Penyebab", self.explainLabel, min_height=150)
        
        self.suggestionLabel = QLabel("")
        suggestion_frame = make_info_panel("Saran", self.suggestionLabel, min_height=120)
        
        self.activityLabel = QLabel("")
        activity_frame = make_info_panel("Rekomendasi Aktivitas", self.activityLabel, min_height=120)

        result_grid.addWidget(gauge_frame, 0, 0, 1, 2, Qt.AlignHCenter)
        result_grid.addWidget(explain_frame, 1, 0)
        result_grid.addWidget(suggestion_frame, 1, 1)
        result_grid.addWidget(activity_frame, 2, 0, 1, 2)
        
        self.resultPanel.setLayout(result_grid)
        
        # ScrollArea tanpa border
        self.resultScroll = QScrollArea()
        self.resultScroll.setWidgetResizable(True)
        self.resultScroll.setWidget(self.resultPanel)
        self.resultScroll.setFrameShape(QFrame.NoFrame)
        self.resultScroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.resultScroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.resultScroll.setStyleSheet("QScrollArea{ background: transparent; border: none; }")
        self.resultScroll.setMaximumHeight(420)
        self.resultScroll.hide()
        
        card_layout.addWidget(self.resultScroll)
        self._last_model_results = None
        self._other_model_index = 0

        home_layout = QHBoxLayout()
        home_layout.setContentsMargins(0, 12, 0, 0)
        home_layout.addItem(QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))
        self.btnHome = NeonButton("Kembali ke Menu Utama")
        self.btnHome.clicked.connect(self.go_home)
        home_layout.addWidget(self.btnHome)
        home_layout.addItem(QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))
        card_layout.addLayout(home_layout)
        apply_shadow(self.btnHome, blur=12, y_offset=4)

        # add top-right help button
        header_bar = QHBoxLayout()
        header_bar.addStretch()
        self.btnHelp = QPushButton("?")
        self.btnHelp.setFixedSize(36,36)
        self.btnHelp.setStyleSheet("""
            QPushButton{ background: rgba(255,255,255,0.06); color: #e6f0ff; border-radius: 18px; font-weight: 700; }
            QPushButton:hover{ background: rgba(255,255,255,0.10); }
        """)
        self.btnHelp.clicked.connect(self.toggle_help)
        main_layout.insertLayout(0, header_bar)
        header_bar.addWidget(self.btnHelp)

        main_layout.addStretch()
        main_layout.addWidget(card)
        main_layout.addStretch()

        left_container = QWidget()
        left_container.setLayout(main_layout)

        help_text = (
            "<b style='font-size: 14px; color: #7fffd4;'>Petunjuk Mengisi (Jenis Stress):</b><br><br>"
            
            "<div style='line-height: 1.6; color: #cfe8ff;'>"
            "  • <b>Kejujuran Jawaban:</b> Pilih jawaban yang paling sesuai dengan pengalaman atau "
            "  kondisi yang Anda rasakan saat ini demi akurasi hasil.<br><br>"
            
            "  • <b>Navigasi Kuesioner:</b><br>"
            "    - Gunakan tombol <b style='color: #7fffd4;'>Lanjut →</b> untuk menyimpan jawaban dan pindah ke soal berikutnya.<br>"
            "    - Gunakan tombol <b style='color: #ffd580;'>← Kembali</b> jika ingin meninjau atau mengubah jawaban sebelumnya.<br><br>"
            
            "  • <b>Interpretasi Hasil:</b><br>"
            "    Setelah pertanyaan terakhir selesai, sistem akan menampilkan panel hasil prediksi yang mencakup "
            "    <b>Persentase Keyakinan</b>, <b>Penjelasan Medis</b>, serta <b>Saran Aktivitas</b> di bagian bawah kartu kuesioner."
            "</div><br>"
            
            "<hr style='border: none; background: rgba(255,255,255,0.1); height: 1px;'><br>"
            "<i style='font-size: 11px; color: #ffd580;'>Catatan: Progress bar di atas pertanyaan menunjukkan sejauh mana pengisian kuesioner Anda.</i>"
        )
        self.helpPanel = make_help_panel("Petunjuk - Jenis Stress", help_text, width=360, on_close=lambda: self.set_help_visible(False))

        root = QHBoxLayout()
        root.addWidget(left_container)
        root.addWidget(self.helpPanel)
        self.setLayout(root)

        self.show_question()
        sanitize_emojis_in_widget(self)
        try:
            if hasattr(self, 'gaugeModelLabel'):
                self.gaugeModelLabel.setContentsMargins(0, 15, 0, 0)
        except Exception:
            pass

        try:
            self.gauge.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            for btn in self.findChildren(QPushButton):
                if btn.text().strip().lower().startswith("lihat model lain"):
                    btn.setMaximumWidth(520)
                    btn.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
            try:
                parent_frame = getattr(self, 'gauge').parent()
                if parent_frame is not None:
                    l = parent_frame.layout()
                    if isinstance(l, QVBoxLayout):
                        for i in range(l.count()):
                            it = l.itemAt(i)
                            w = it.widget()
                            if w is getattr(self, 'gauge'):
                                if not (i+1 < l.count() and l.itemAt(i+1) and l.itemAt(i+1).spacerItem()):
                                    l.insertSpacing(i+1, 14)
                                break
                        for j in range(l.count()):
                            it2 = l.itemAt(j)
                            w2 = it2.widget()
                            if isinstance(w2, QPushButton) and 'lihat model' in w2.text().lower():
                                if not (j-1 >= 0 and l.itemAt(j-1) and l.itemAt(j-1).spacerItem()):
                                    l.insertSpacing(j, 8)
                                break
            except Exception:
                pass
        except Exception:
            pass

    def set_help_visible(self, visible: bool):
        self.helpPanel.setVisible(visible)
        self.btnHelp.setText("✖" if visible else "?")

    def toggle_help(self):
        self.set_help_visible(not self.helpPanel.isVisible())

        self.show_question()

    def show_question(self):
        if self.current_question >= len(self.questions):
            self.predict_stress()
            return
        
        category, question, options = self.questions[self.current_question]
        
        self.progressBar.setValue(self.current_question)
        self.categoryLabel.setText(category.upper())
        self.questionLabel.setText(question)

        while self.radioLayout.count():
            item = self.radioLayout.takeAt(0)
            if item.widget(): item.widget().deleteLater()

        self.current_radio_group, _, buttons = make_radio_group(options, self.radioLayout)

        if self.current_question < len(self.answers):
            idx = self.answers[self.current_question]
            if idx != -1: buttons[idx].setChecked(True)

        self.btnBack.setEnabled(self.current_question > 0)
        self.btnNext.setText("Selesai" if self.current_question == len(self.questions) - 1 else "Lanjut →")

    def next_question(self):
        if self.current_radio_group:
            selected_id = self.current_radio_group.checkedId()
            if selected_id == -1: return

            if self.current_question < len(self.answers):
                self.answers[self.current_question] = selected_id
            else:
                self.answers.append(selected_id)
            
            self.current_question += 1
            self.show_question()

    def back_question(self):
        if self.current_question > 0:
            self.current_question -= 1
            self.show_question()

    def predict_stress(self):
        try:
            if hasattr(self, 'inlineMessageLabel'):
                self.inlineMessageLabel.hide()
                self.inlineMessageLabel.setText("")
        
            features = np.array([self.answers])
            x_scaled = self.scaler.transform(features)
            results = predict_with_all_models(self.models, x_scaled)

            preds = [v["pred"] for v in results.values()]
            from collections import Counter
            final_prediction = Counter(preds).most_common(1)[0][0]

            mapping = {0: "Distress", 1: "Eustress", 2: "Tidak Ada Stres"}
            title = mapping[final_prediction]

            # Header Hasil
            if hasattr(self, 'summaryHeader'):
                self.summaryHeader.setStyleSheet("font-size:20px; font-weight:800; color:#e6f0ff; margin-top:6px; letter-spacing:1px; text-transform:uppercase;")
                apply_glow(self.summaryHeader, QColor(80,220,200,160), blur=24)
                self.summaryHeader.setText(f"HASIL: <span style='color:#7fffd4; font-weight:900; font-size:22px;'>{title.upper()}</span>")
                self.summaryHeader.show()

            top_models = sorted(results.items(), key=lambda kv: kv[1].get("proba", 0.0), reverse=True)
            best_name, best_res = top_models[0]
            best_proba = best_res.get("proba", 1.0) * 100.0

            self._last_model_results = top_models
            self._other_model_index = 0

            # Tampilkan hasil
            self.resultScroll.show()
            self.gauge.set_target(best_proba)
            self.gaugeModelLabel.setText(f"Model: {best_name} (terbaik) — {title} ({int(round(best_proba))}%)")
            
            # Render konten teks
            self._render_model_to_ui(best_name, best_res)

            # Disable inputs
            self.answerCombo.setEnabled(False)
            self.btnNext.setEnabled(False)
            self.btnBack.setEnabled(False)

        except Exception as e:
            if hasattr(self, 'inlineMessageLabel'):
                self.inlineMessageLabel.setText("Error saat melakukan prediksi: " + str(e))
                self.inlineMessageLabel.setStyleSheet("color: #ff6b6b; background: rgba(255,80,80,0.04); padding:6px; border-radius:6px;")
                self.inlineMessageLabel.show()
            try:
                self.answerCombo.setEnabled(True)
                self.btnNext.setEnabled(True)
                self.btnBack.setEnabled(True)
            except Exception:
                pass
            return

    def _render_model_to_ui(self, model_name, model_res, is_best=False):
        pred = model_res.get("pred")
        proba = model_res.get("proba", 1.0)
        mapping = {0: "Distress", 1: "Eustress", 2: "Tidak Ada Stres"}

        content = {
            0: {
                "explain": (
                    "<b>Distress (Stres Negatif):</b> Anda menunjukkan tanda-tanda Distress (kecemasan, gangguan tidur, perubahan emosi). Kondisi ini terjadi ketika tekanan yang Anda alami melampaui kemampuan Anda untuk mengatasinya (coping mechanism). "
                    "Secara faktual, distress dapat memicu hormon kortisol berlebih yang menyebabkan gejala fisik seperti detak jantung cepat, gangguan tidur, dan kelelahan kronis. "
                    "Penyebab umum meliputi tekanan akademik yang tidak terkelola, konflik hubungan yang berkepanjangan, atau masalah kesehatan yang menekan kesejahteraan mental."
                ),
                "suggest": (
                    "Fokuslah pada strategi koping proaktif. Gunakan teknik <i>Reframing</i> (mengubah sudut pandang) untuk melihat masalah sebagai tantangan kecil yang bisa dipecah. "
                    "Sangat disarankan untuk mencari dukungan sosial dari orang kepercayaan atau tenaga profesional jika perasaan kewalahan bertahan lebih dari dua minggu. "
                    "Tetapkan batasan (boundaries) yang tegas terhadap beban tugas tambahan yang tidak mendesak."
                ),
                "activity": (
                    "- <b>Teknik Pernapasan 4-7-8:</b> Tarik napas (4 dtk), tahan (7 dtk), buang napas (8 dtk) untuk menenangkan sistem saraf.\n"
                    "- <b>Grounding 5-4-3-2-1:</b> Sebutkan 5 benda yang dilihat, 4 yang disentuh, 3 yang didengar, 2 yang dicium, dan 1 yang dirasa.\n"
                    "- <b>Journaling Emosi:</b> Tuliskan kecemasan Anda di atas kertas untuk mengeluarkan beban pikiran.\n"
                    "- <b>Progressive Muscle Relaxation:</b> Mengencangkan dan melepaskan otot dari kaki hingga kepala secara bergantian."
                ),
            },
            1: {
                "explain": (
                    "<b>Eustress (Stres Positif):</b> Ini adalah bentuk stres yang menguntungkan dan memotivasi. Eustress bersifat jangka pendek dan dirasakan sebagai tantangan "
                    "yang masih dalam batas kemampuan Anda. Secara biologis, ini meningkatkan fokus dan kinerja (flow state). "
                    "Penyebab biasanya berupa kesempatan baru, kompetisi sehat, atau proyek menantang yang memberikan rasa kegembiraan dan antusiasme."
                ),
                "suggest": (
                    "Manfaatkan energi eustress ini untuk meningkatkan produktivitas, namun tetap waspadai ambang batas kelelahan agar tidak berubah menjadi distress. "
                    "Gunakan metode <i>Time Blocking</i> atau Teknik Pomodoro untuk menjaga ritme kerja yang sehat. "
                    "Jangan lupa untuk merayakan pencapaian kecil guna mempertahankan motivasi jangka panjang."
                ),
                "activity": (
                    "- <b>Goal Setting:</b> Buat daftar target harian menggunakan metode SMART (Specific, Measurable, Achievable, Relevant, Time-bound).\n"
                    "- <b>Olahraga Intensitas Sedang:</b> Lari atau HIIT selama 20-30 menit untuk menyalurkan energi adrenalin yang meningkat.\n"
                    "- <b>Hobi Kreatif:</b> Salurkan fokus tinggi Anda pada aktivitas seperti bermain musik, melukis, atau coding yang memicu kondisi 'flow'.\n"
                    "- <b>Refleksi Diri:</b> Evaluasi apa yang memicu motivasi Anda hari ini untuk dipelajari di masa depan."
                ),
            },
            2: {
                "explain": (
                    "<b>Kondisi Homeostasis (Tidak Ada Stres Signifikan):</b> Anda saat ini berada dalam kondisi keseimbangan emosional yang stabil. "
                    "Sistem saraf Anda berfungsi pada tingkat dasar tanpa ancaman yang mendesak. Meskipun positif, kondisi ini adalah waktu terbaik untuk membangun "
                    "'cadangan resiliensi' atau ketahanan mental agar Anda lebih siap menghadapi tantangan di masa depan."
                ),
                "suggest": (
                    "Fokuslah pada pemeliharaan (maintenance) kesehatan mental. Lakukan praktik 'Self-Care' secara rutin bukan sebagai pelarian, melainkan sebagai gaya hidup. "
                    "Jaga kualitas tidur 7-9 jam setiap malam dan pastikan asupan nutrisi seimbang untuk mendukung fungsi kognitif otak. "
                    "Tetaplah terhubung dengan komunitas sosial untuk menjaga rasa memiliki (belonging)."
                ),
                "activity": (
                    "- <b>Praktik Gratitude (Syukur):</b> Tuliskan 3 hal kecil yang Anda syukuri setiap hari untuk memperkuat jalur saraf positif.\n"
                    "- <b>Meditasi Mindfulness:</b> Luangkan 5-10 menit untuk melatih kesadaran penuh terhadap saat ini tanpa menghakimi pikiran.\n"
                    "- <b>Eksplorasi Skill Baru:</b> Gunakan energi yang stabil untuk mempelajari hobi atau bahasa baru yang memperkaya diri.\n"
                    "- <b>Social Connection:</b> Atur waktu berkumpul atau berdiskusi mendalam dengan teman untuk mempererat ikatan emosional."
                ),
            }
        }

        data = content.get(pred, {"explain":"","suggest":"","activity":""})
        title = mapping.get(pred, str(pred))
        self.explainLabel.setText(f"<div style='font-weight:600; font-size:12px; color:#ffffff;'>{title}</div><div style='margin-top:6px; color:#dbeeff;'>{data['explain']}</div>")
        self.suggestionLabel.setText(f"<div style='color:#dbeeff;'>{data['suggest']}</div>")
        self.activityLabel.setText(f"<div style='color:#dbeeff;'>{data['activity']}</div>")

    def _cycle_other_models(self):
        if not self._last_model_results:
            return
        max_show = len(self._last_model_results)
        self._other_model_index = (self._other_model_index + 1) % max_show
        name, res = self._last_model_results[self._other_model_index]
        mapping = {0: "Distress", 1: "Eustress", 2: "Tidak Ada Stres"}
        proba_pct = int(round(res.get('proba', 1.0) * 100))
        is_best = (self._other_model_index == 0)
        badge = " (terbaik)" if is_best else ""
        
        self.gauge.set_target(proba_pct)
        self.gaugeModelLabel.setText(f"Model: {name}{badge} — {mapping.get(res.get('pred'), str(res.get('pred')))} ({proba_pct}%)")
        self._render_model_to_ui(name, res, is_best=is_best)

    def reset_questionnaire(self):
        self.current_question = 0
        self.answers = []
        self.answerCombo.setEnabled(True)
        self.btnNext.setEnabled(True)
        self.btnBack.setEnabled(False)
        try:
            if hasattr(self, 'resultPanel'):
                if hasattr(self, 'resultScroll'):
                    self.resultScroll.hide()
                else:
                    self.resultPanel.hide()
                self.gauge.set_target(0)
                self.gaugeModelLabel.setText("")
                self.explainLabel.setText("")
                self.suggestionLabel.setText("")
                self.activityLabel.setText("")
            if hasattr(self, 'resultHeading'):
                self.resultHeading.hide()
                self.resultHeading.setText("Hasil Prediksi")
            if hasattr(self, 'inlineMessageLabel'):
                self.inlineMessageLabel.hide()
                self.inlineMessageLabel.setText("")
            if hasattr(self, 'summaryHeader'):
                self.summaryHeader.hide()
                self.summaryHeader.setText("")
        except Exception:
            pass
        self.show_question()

    def go_home(self):
        try:
            self.reset_questionnaire()
            parent = self.parent()
            if parent is not None:
                parent.setCurrentIndex(0)
            if hasattr(self, 'inlineConfirm'):
                self.inlineConfirm.hide()
        except Exception:
            pass


# ============================================================
# Halaman Prediksi Dataset 2
# ============================================================

class PageDataset2(QWidget):
    def __init__(self):
        super().__init__()

        self.scaler = load_model("model/scaler_levelStress.pkl")

        self.models = {
            "SVM": load_model("model/levelStress_svm.pkl"),
            "RandomForest": load_model("model/levelStress_rf.pkl"),
            "KNN": load_model("model/levelStress_knn.pkl"),
            "DecisionTree": load_model("model/levelStress_dt.pkl")
        }

        try:
            with open("model/feature_names_levelStress.json", "r", encoding="utf-8") as f:
                self.feature_names = json.load(f)
            self.expected_features = len(self.feature_names)
        except Exception:
            self.feature_names = None
            self.expected_features = getattr(self.scaler, "n_features_in_", None)

        # Daftar pertanyaan
        self.questions = [
            ("anxiety_level", "Seberapa tinggi tingkat kecemasan Anda? (angka)", "int"),
            ("self_esteem", "Seberapa tinggi rasa percaya diri Anda? (angka)", "int"),
            ("mental_health_history", "Apakah Anda memiliki riwayat masalah kesehatan mental?", "binary"),
            ("depression", "Skor depresi Anda (angka)", "int"),
            ("headache", "Seberapa sering Anda mengalami sakit kepala?", "likert"),
            ("blood_pressure", "Bagaimana kondisi tekanan darah Anda?", "likert"),
            ("sleep_quality", "Bagaimana kualitas tidur Anda?", "likert"),
            ("breathing_problem", "Apakah Anda mengalami masalah pernapasan?", "likert"),
            ("noise_level", "Seberapa bising lingkungan sekitar Anda?", "likert"),
            ("living_conditions", "Bagaimana kondisi tempat tinggal Anda?", "likert"),
            ("safety", "Seberapa aman lingkungan tempat tinggal Anda?", "likert"),
            ("basic_needs", "Apakah kebutuhan dasar Anda terpenuhi?", "likert"),
            ("academic_performance", "Bagaimana performa akademik Anda?", "likert"),
            ("study_load", "Seberapa berat beban studi Anda?", "likert"),
            ("teacher_student_relationship", "Bagaimana hubungan Anda dengan dosen/guru?", "likert"),
            ("future_career_concerns", "Seberapa khawatir Anda tentang karir di masa depan?", "likert"),
            ("social_support", "Seberapa kuat dukungan sosial yang Anda rasakan?", "likert"),
            ("peer_pressure", "Seberapa besar tekanan dari teman sebaya?", "likert"),
            ("extracurricular_activities", "Apakah aktivitas ekstrakurikuler mempengaruhi Anda?", "likert"),
            ("bullying", "Apakah Anda mengalami bullying atau intimidasi?", "likert"),
        ]

        self.option_mapping = {
            "headache": ["Tidak Pernah", "Jarang", "Kadang", "Sering", "Sangat Sering"],
            "blood_pressure": ["Rendah", "Normal", "Cukup Tinggi", "Tinggi", "Sangat Tinggi"],
            "sleep_quality": ["Sangat Buruk", "Buruk", "Cukup", "Baik", "Sangat Baik"],
            "breathing_problem": ["Tidak Ada", "Ringan", "Sedang", "Berat", "Sangat Berat"],
            "noise_level": ["Sangat Buruk", "Buruk", "Cukup", "Baik", "Sangat Baik"],
            "living_conditions": ["Sangat Buruk", "Buruk", "Cukup", "Baik", "Sangat Baik"],
            "safety": ["Sangat Tidak Aman", "Tidak Aman", "Cukup Aman", "Aman", "Sangat Aman"],
            "basic_needs": ["Tidak Terpenuhi", "Kurang Terpenuhi", "Cukup Terpenuhi", "Terpenuhi", "Sangat Terpenuhi"],
            "academic_performance": ["Sangat Buruk", "Buruk", "Cukup", "Baik", "Sangat Baik"],
            "study_load": ["Sangat Buruk", "Buruk", "Cukup", "Baik", "Sangat Baik"],
            "teacher_student_relationship": ["Sangat Buruk", "Buruk", "Cukup", "Baik", "Sangat Baik"],
            "future_career_concerns": ["Tidak Khawatir", "Cukup Khawatir", "Biasa Saja", "Khawatir", "Sangat Khawatir"],
            "social_support": ["Sangat Buruk", "Buruk", "Cukup", "Baik", "Sangat Baik"],
            "peer_pressure": ["Tidak Pernah", "Jarang", "Kadang", "Sering", "Sangat Sering"],
            "extracurricular_activities": ["Sangat Buruk", "Buruk", "Cukup", "Baik", "Sangat Baik"],
            "bullying": ["Tidak Pernah", "Jarang", "Kadang", "Sering", "Sangat Sering"]
        }

        self.current_question = 0
        self.answers = []

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(24,24,24,24)

        card = QFrame() 
        card.setObjectName("card")
        card_layout = QVBoxLayout()
        card_layout.setSpacing(12)
        card.setLayout(card_layout)
        apply_shadow(card, blur=20, y_offset=8)
        # Header kategori (sederhana untuk level)
        self.categoryLabel = QLabel("")
        self.categoryLabel.setFont(QFont("Segoe UI", 11, QFont.Bold))
        self.categoryLabel.setStyleSheet("color: #a6e1ff;")
        card_layout.addWidget(self.categoryLabel)
        # Pertanyaan
        self.questionLabel = QLabel("")
        self.questionLabel.setFont(QFont("Segoe UI", 14))
        self.questionLabel.setWordWrap(True)
        self.questionLabel.setStyleSheet("color: white;")
        card_layout.addWidget(self.questionLabel)
        # Area jawaban
        self.inputLine = QLineEdit()
        self.inputLine.setValidator(QIntValidator(0, 1000, self))
        self.inputLine.setStyleSheet("background: rgba(255,255,255,0.06); color: white; border-radius:8px; padding:8px;")
        # Slider untuk input tipe 'int' (0-30)
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, 30)
        self.slider.setValue(0)
        self.slider.setTickPosition(self.slider.TicksBelow)
        self.slider.setTickInterval(5)
        self.slider.setStyleSheet("QSlider::handle:horizontal{ background: #6a11cb; width: 14px; }")

        self.sliderLabel = QLabel("0")
        self.sliderLabel.setFont(QFont("Segoe UI", 11))
        self.sliderLabel.setStyleSheet("color: #e6f0ff; min-width: 28px;")
        self.slider.valueChanged.connect(lambda v: self.sliderLabel.setText(str(v)))

        # layout untuk slider + label
        slider_layout = QHBoxLayout()
        slider_layout.addWidget(self.sliderLabel)
        slider_layout.addWidget(self.slider)

        card_layout.addWidget(self.inputLine)
        # card_layout.addWidget(self.inputCombo)
        card_layout.addLayout(slider_layout)

        self.radioLayout = QVBoxLayout()
        card_layout.addLayout(self.radioLayout)
        self.current_radio_group = None

        # sembunyikan slider sampai dibutuhkan
        self.slider.hide()
        self.sliderLabel.hide()

        # Progress
        self.progressBar = QProgressBar()
        self.progressBar.setRange(0, len(self.questions))
        self.progressBar.setValue(0)
        self.progressBar.setTextVisible(False)
        self.progressBar.setFixedHeight(8)
        self.progressBar.setStyleSheet("QProgressBar{ background: rgba(255,255,255,0.04); border-radius:4px; } QProgressBar::chunk{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #6a11cb, stop:1 #2575fc); border-radius:4px; }")
        card_layout.addWidget(self.progressBar)

        # Nav buttons
        button_layout = QHBoxLayout()
        self.btnBack = NeonButton("← Kembali")
        self.btnBack.clicked.connect(self.back_question)
        self.btnNext = NeonButton("Lanjut →")
        self.btnNext.clicked.connect(self.next_question)
        button_layout.addWidget(self.btnBack)
        button_layout.addWidget(self.btnNext)
        card_layout.addLayout(button_layout)

        # Explicit heading for results (hidden until results shown)
        self.resultHeading = QLabel("Hasil Prediksi")
        self.resultHeading.setFont(QFont("Segoe UI", 13, QFont.Bold))
        self.resultHeading.setStyleSheet("color: #e6f0ff; margin-top: 10px;")
        self.resultHeading.hide()
        card_layout.addWidget(self.resultHeading)

        # Inline message area for warnings/errors (hidden by default)
        self.inlineMessageLabel = QLabel("")
        self.inlineMessageLabel.setWordWrap(True)
        self.inlineMessageLabel.setStyleSheet("color: #ffd580; background: rgba(255,215,100,0.04); padding:6px; border-radius:6px;")
        self.inlineMessageLabel.hide()
        card_layout.addWidget(self.inlineMessageLabel)

        # Centered summary header (hidden until results)
        self.summaryHeader = QLabel("")
        self.summaryHeader.setAlignment(Qt.AlignCenter)
        self.summaryHeader.setStyleSheet("font-size:18px; font-weight:700; color: #e6f0ff; margin-top:6px;")
        self.summaryHeader.hide()
        card_layout.addWidget(self.summaryHeader, alignment=Qt.AlignHCenter)

        # ----------------------------------
        # Result panel: 4 sections (gauge, penjelasan, saran, rekomendasi)
        # ----------------------------------
       
        self.resultPanel = QFrame()
        self.resultPanel.setObjectName("resultPanel")
        self.resultPanel.setStyleSheet("#resultPanel{ background: rgba(255,255,255,0.02); border-radius:12px; border: none; }")
        result_grid = QGridLayout()
        result_grid.setSpacing(12)
        result_grid.setContentsMargins(12,24,12,12)
        # Section 1: Gauge + model info
        self.gauge = GaugeWidget(180)
        self.gaugeModelLabel = QLabel("")
        self.gaugeModelLabel.setAlignment(Qt.AlignCenter)
        self.gaugeModelLabel.setContentsMargins(0, 50, 0, 0)
        self.gaugeModelLabel.setStyleSheet("color: #e6f0ff; font-weight: 700; font-size: 12px;")
        self.btnCycleModels = NeonButton("Lihat Model Lain")
        self.btnCycleModels.setFixedHeight(36)
        self.btnCycleModels.clicked.connect(self._cycle_other_models)

        gauge_v = QVBoxLayout()
        gauge_v.setSpacing(8)
        gauge_v.addWidget(self.gauge, alignment=Qt.AlignCenter)
        gauge_v.addWidget(self.gaugeModelLabel)
        gauge_v.addWidget(self.btnCycleModels)
        gauge_frame = QFrame()
        gauge_frame.setLayout(gauge_v)
        apply_shadow(gauge_frame, blur=16, y_offset=6)

        # Section 2, 3, 4
        self.explainLabel = QLabel("")
        explain_frame = make_info_panel("Penjelasan & Penyebab", self.explainLabel, min_height=150)
        self.suggestionLabel = QLabel("")
        suggestion_frame = make_info_panel("Saran", self.suggestionLabel, min_height=120)
        self.activityLabel = QLabel("")
        activity_frame = make_info_panel("Rekomendasi Aktivitas", self.activityLabel, min_height=120)
        result_grid.addWidget(gauge_frame, 0, 0, 1, 2, Qt.AlignHCenter)
        result_grid.addWidget(explain_frame, 1, 0)
        result_grid.addWidget(suggestion_frame, 1, 1)
        result_grid.addWidget(activity_frame, 2, 0, 1, 2)
        self.resultPanel.setLayout(result_grid)
        # scrollArea 
        self.resultScroll = QScrollArea()
        self.resultScroll.setWidgetResizable(True)
        self.resultScroll.setWidget(self.resultPanel)
        self.resultScroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.resultScroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.resultScroll.setStyleSheet("""
            QScrollArea { 
                background: transparent; 
                border: none; 
            }
            QScrollArea > QWidget > QWidget { 
                background: transparent; 
            }
        """)
        self.resultScroll.setFrameShape(QFrame.NoFrame)
        self.resultScroll.setMaximumHeight(420)
        self.resultScroll.hide()
        card_layout.addWidget(self.resultScroll)
        self._last_model_results = None
        self._other_model_index = 0
        # Tombol kembali ke Menu Utama
        home_layout = QHBoxLayout()
        home_layout.setContentsMargins(0, 12, 0, 0)
        home_layout.addItem(QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))
        self.btnHome = NeonButton("🏠 Kembali ke Menu Utama")
        self.btnHome.clicked.connect(self.go_home)
        home_layout.addWidget(self.btnHome)
        home_layout.addItem(QSpacerItem(40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum))
        card_layout.addLayout(home_layout)
        apply_shadow(self.btnHome, blur=12, y_offset=4)

        # add top-right help button
        header_bar = QHBoxLayout()
        header_bar.addStretch()
        self.btnHelp = QPushButton("?")
        self.btnHelp.setFixedSize(36,36)
        self.btnHelp.setStyleSheet("""
            QPushButton{ background: rgba(255,255,255,0.06); color: #e6f0ff; border-radius: 18px; font-weight: 700; }
            QPushButton:hover{ background: rgba(255,255,255,0.10); }
        """)
        self.btnHelp.clicked.connect(self.toggle_help)
        main_layout.insertLayout(0, header_bar)
        header_bar.addWidget(self.btnHelp)

        main_layout.addStretch()
        main_layout.addWidget(card)
        main_layout.addStretch()

        left_container = QWidget()
        left_container.setLayout(main_layout)

        help_text = (
            "<b style='font-size: 14px; color: #7fffd4;'>Petunjuk Mengisi (Level Stress):</b><br><br>"
            "• Untuk jawaban angka, masukkan nilai numerik.<br>"
            "• Skala Likert: 1 (Sangat Rendah) s/d 5 (Sangat Tinggi).<br><br>"
            
            "<table border='0' cellpadding='4' style='color: #cfe8ff; border-collapse: collapse;'>"
            "  <tr style='background-color: rgba(255,255,255,0.1);'>"
            "    <th align='left'>Rentang Skor</th>"
            "    <th align='left'>Indikator</th>"
            "  </tr>"
            "  <tr>"
            "    <td>0 sampai 10</td>"
            "    <td><b>Rendah</b></td>"
            "  </tr>"
            "  <tr style='background-color: rgba(255,255,255,0.05);'>"
            "    <td>11 sampai 20</td>"
            "    <td><b>Sedang</b></td>"
            "  </tr>"
            "  <tr>"
            "    <td>21 sampai 30</td>"
            "    <td><b>Tinggi</b></td>"
            "  </tr>"
            "</table><br>"
            
            "<i style='font-size: 11px; color: #ffd580;'>*Sistem otomatis menyesuaikan fitur jika input tidak lengkap.</i>"
        )
        self.helpPanel = make_help_panel("Petunjuk - Level Stress", help_text, width=360, on_close=lambda: self.set_help_visible(False))

        root = QHBoxLayout()
        root.addWidget(left_container)
        root.addWidget(self.helpPanel)
        self.setLayout(root)
        self.show_question()
        sanitize_emojis_in_widget(self)
        try:
            if hasattr(self, 'gaugeModelLabel'):
                self.gaugeModelLabel.setContentsMargins(0, 12, 0, 0)
        except Exception:
            pass
        try:
            self.gauge.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            for btn in self.findChildren(QPushButton):
                if btn.text().strip().lower().startswith("lihat model lain"):
                    btn.setMaximumWidth(520)
                    btn.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
            try:
                parent_frame = getattr(self, 'gauge').parent()
                if parent_frame is not None:
                    l = parent_frame.layout()
                    if isinstance(l, QVBoxLayout):
                        for i in range(l.count()):
                            it = l.itemAt(i)
                            w = it.widget()
                            if w is getattr(self, 'gauge'):
                                if not (i+1 < l.count() and l.itemAt(i+1) and l.itemAt(i+1).spacerItem()):
                                    l.insertSpacing(i+1, 14)
                                break
                        for j in range(l.count()):
                            it2 = l.itemAt(j)
                            w2 = it2.widget()
                            if isinstance(w2, QPushButton) and 'lihat model' in w2.text().lower():
                                if not (j-1 >= 0 and l.itemAt(j-1) and l.itemAt(j-1).spacerItem()):
                                    l.insertSpacing(j, 8)
                                break
            except Exception:
                pass
        except Exception:
            pass

    def set_help_visible(self, visible: bool):
        self.helpPanel.setVisible(visible)
        self.btnHelp.setText("✖" if visible else "?")

    def toggle_help(self):
        self.set_help_visible(not self.helpPanel.isVisible())

        self.show_question()

    def show_question(self):
        if self.current_question >= len(self.questions):
            self.predict_level()
            return
        
        self.slider.hide()
        self.sliderLabel.hide()
        self.inputLine.hide()

        while self.radioLayout.count():
            item = self.radioLayout.takeAt(0)
            if item.widget(): item.widget().deleteLater()

        key, qtext, qtype = self.questions[self.current_question]
        self.questionLabel.setText(qtext)
        self.progressBar.setValue(self.current_question)

        if qtype == "int":
            self.slider.show()
            self.sliderLabel.show()
            val = self.answers[self.current_question] if self.current_question < len(self.answers) else 0
            self.slider.setValue(int(val))

        elif qtype in ["likert", "binary"]:
            if qtype == "binary":
                options = ["Tidak", "Ya"]
            else:
                options = self.option_mapping.get(key, ["1", "2", "3", "4", "5"])
            
            self.current_radio_group, _, buttons = make_radio_group(options, self.radioLayout)

            if self.current_question < len(self.answers):
                idx = self.answers[self.current_question]
                if qtype == "likert": idx = int(idx) - 1 
                if 0 <= idx < len(buttons): buttons[idx].setChecked(True)

        self.btnBack.setEnabled(self.current_question > 0)
        self.btnNext.setText("Selesai" if self.current_question == len(self.questions) - 1 else "Lanjut →")

    def next_question(self):
        key, qtext, qtype = self.questions[self.current_question]
        val = None

        if qtype == "int":
            val = self.slider.value()
        elif qtype in ["likert", "binary"]:
            selected_id = self.current_radio_group.checkedId()
            if selected_id == -1: return
            val = (selected_id + 1) if qtype == "likert" else selected_id

        if self.current_question < len(self.answers):
            self.answers[self.current_question] = val
        else:
            self.answers.append(val)

        self.current_question += 1
        self.inputLine.clear()
        self.slider.setValue(0)
        self.show_question()

    def back_question(self):
        if self.current_question > 0:
            self.current_question -= 1
            self.show_question()

    def predict_level(self):
        try:
            if hasattr(self, 'inlineMessageLabel'):
                self.inlineMessageLabel.hide()
                self.inlineMessageLabel.setText("")
            mapped = list(self.answers)

            expected = self.expected_features
            if expected is not None:
                if len(mapped) < expected:
                    diff = expected - len(mapped)
                    mapped.extend([3] * diff)
                    if hasattr(self, 'inlineMessageLabel'):
                        self.inlineMessageLabel.setText(f"Peringatan: Input berjumlah {len(self.answers)} fitur, model mengharapkan {expected}. Menambahkan {diff} nilai netral otomatis.")
                        self.inlineMessageLabel.setStyleSheet("color: #ffd580; background: rgba(255,215,100,0.04); padding:6px; border-radius:6px;")
                        self.inlineMessageLabel.show()
                elif len(mapped) > expected:
                    mapped = mapped[:expected]
                    if hasattr(self, 'inlineMessageLabel'):
                        self.inlineMessageLabel.setText(f"Peringatan: Ada {len(self.answers)} fitur, tetapi model mengharapkan {expected}. Fitur tambahan akan dibuang.")
                        self.inlineMessageLabel.setStyleSheet("color: #ffd580; background: rgba(255,215,100,0.04); padding:6px; border-radius:6px;")
                        self.inlineMessageLabel.show()

            features = np.array([mapped])
            x_scaled = self.scaler.transform(features)
            results = predict_with_all_models(self.models, x_scaled)
            
            preds = [v["pred"] for v in results.values()]
            from collections import Counter
            final_prediction = Counter(preds).most_common(1)[0][0]

            level_map = {0: "Stress Rendah", 1: "Stress Sedang", 2: "Stress Tinggi"}
            title = level_map.get(final_prediction, str(final_prediction))

            if hasattr(self, 'summaryHeader'):
                self.summaryHeader.setStyleSheet("font-size:20px; font-weight:800; color:#e6f0ff; margin-top:6px; letter-spacing:1px; text-transform:uppercase;")
                apply_glow(self.summaryHeader, QColor(80,220,200,160), blur=24)
                self.summaryHeader.setText(f"HASIL: <span style='color:#7fffd4; font-weight:900; font-size:22px;'>{title.upper()}</span>")
                self.summaryHeader.show()

            # Ambil model terbaik
            top_models = sorted(results.items(), key=lambda kv: kv[1].get("proba", 0.0), reverse=True)
            best_name, best_res = top_models[0]
            best_proba = best_res.get("proba", 1.0) * 100.0
            self._last_model_results = top_models
            self._other_model_index = 0
            self.resultScroll.show()
            
            # Update Gauge
            self.gauge.set_target(best_proba)
            self.gaugeModelLabel.setText(f"Model: {best_name} (terbaik) — {title} ({int(round(best_proba))}%)")
            self._render_model_to_ui_level(best_name, best_res)

            self.slider.setEnabled(False)
            self.btnNext.setEnabled(False)
            self.btnBack.setEnabled(False)

        except Exception as e:
            if hasattr(self, 'inlineMessageLabel'):
                self.inlineMessageLabel.setText("Error saat melakukan prediksi: " + str(e))
                self.inlineMessageLabel.setStyleSheet("color: #ff6b6b; background: rgba(255,80,80,0.04); padding:6px; border-radius:6px;")
                self.inlineMessageLabel.show()
            try:
                self.inputLine.setEnabled(True)
                self.slider.setEnabled(True)
                self.sliderLabel.setEnabled(True)
                self.btnNext.setEnabled(True)
                self.btnBack.setEnabled(False)
            except Exception:
                pass
            return

    def _render_model_to_ui_level(self, model_name, model_res):
        pred = model_res.get("pred")
        proba = model_res.get("proba", 1.0)
        level_map = {0: "Stress Rendah", 1: "Stress Sedang", 2: "Stress Tinggi"}

        content = {
            0: {
                "explain": "Tingkat stres rendah; kemungkinan tidak mengganggu aktivitas. Penyebab bisa kecil seperti beban sementara.",
                "suggest": "Pertahankan tidur dan olahraga, catat perasaan jika ada perubahan.",
                "activity": "Jaga rutinitas sehat, relaksasi ringan, dan social time dengan teman.",
            },
            1: {
                "explain": "Stres sedang; dapat mengurangi produktivitas. Penyebab: beban akademik/kerja atau gangguan lingkungan.",
                "suggest": "Ambil jeda teratur, teknik pernapasan, batasi multitasking.",
                "activity": "Latihan pernapasan, olahraga teratur, dan pertimbangkan sesi konseling singkat.",
            },
            2: {
                "explain": "Stres tinggi; berisiko terhadap kesehatan. Penyebab: tekanan kronis, gangguan tidur, masalah sosial atau kesehatan.",
                "suggest": "Segera cari dukungan profesional, libatkan keluarga/teman, dan atur prioritas.",
                "activity": "Hubungi layanan kesehatan mental, terapi, rutin olahraga intensitas sedang, dan evaluasi beban tugas.",
            }
        }

        data = content.get(pred, {"explain":"","suggest":"","activity":""})
        title = level_map.get(pred, str(pred))
        self.explainLabel.setText(f"<div style='font-weight:600; font-size:12px; color:#ffffff;'>{title}</div><div style='margin-top:6px; color:#dbeeff;'>{data['explain']}</div>")
        self.suggestionLabel.setText(f"<div style='color:#dbeeff;'>{data['suggest']}</div>")
        self.activityLabel.setText(f"<div style='color:#dbeeff;'>{data['activity']}</div>")

    def _cycle_other_models(self):
        if not self._last_model_results:
            return
        max_show = len(self._last_model_results)
        self._other_model_index = (self._other_model_index + 1) % max_show
        name, res = self._last_model_results[self._other_model_index]
        level_map = {0: "Stress Rendah", 1: "Stress Sedang", 2: "Stress Tinggi"}
        proba_pct = int(round(res.get('proba', 1.0) * 100))
        is_best = (self._other_model_index == 0)
        badge = " (terbaik)" if is_best else ""
        
        self.gauge.set_target(proba_pct)
        self.gaugeModelLabel.setText(f"Model: {name}{badge} — {level_map.get(res.get('pred'), str(res.get('pred')))} ({proba_pct}%)")
        self._render_model_to_ui_level(name, res)

    def go_home(self):
        try:
            self.current_question = 0
            self.answers = []
            try:
                self.inputLine.setEnabled(True)
                self.inputLine.clear()
            except Exception:
                pass
            try:
                self.slider.setEnabled(True)
                self.slider.setValue(0)
                self.sliderLabel.setText("0")
            except Exception:
                pass
            self.btnNext.setEnabled(True)
            self.btnBack.setEnabled(False)
            try:
                if hasattr(self, 'resultPanel'):
                    self.resultPanel.hide()
                    self.gauge.set_target(0)
                    self.gaugeModelLabel.setText("")
                    self.explainLabel.setText("")
                    self.suggestionLabel.setText("")
                    self.activityLabel.setText("")
                    if hasattr(self, 'inlineMessageLabel'):
                        self.inlineMessageLabel.hide()
                        self.inlineMessageLabel.setText("")
                    if hasattr(self, 'inlineConfirm'):
                        self.inlineConfirm.hide()
                if hasattr(self, 'resultHeading'):
                    self.resultHeading.hide()
                    self.resultHeading.setText("Hasil Prediksi")
                if hasattr(self, 'summaryHeader'):
                    self.summaryHeader.hide()
                    self.summaryHeader.setText("")
            except Exception:
                pass
            self.show_question()

            parent = self.parent()
            if parent is not None:
                parent.setCurrentIndex(0)
        except Exception:
            pass


# ============================================================
# MAIN APPLICATION
# ============================================================

class stress(QStackedWidget):
    def __init__(self):
        super().__init__()

        self.menu = MenuUtama(self.switch_page)
        self.page1 = PageDataset1()
        self.page2 = PageDataset2()
        try:
            for pg in (self.page1, self.page2):
                for f in pg.findChildren(QFrame):
                    if f.findChild(GaugeWidget) is not None:
                        f.setStyleSheet("background: transparent;")
        except Exception:
            pass
        try:
            for pg in (self.page1, self.page2):
                def _make_show_confirm(p):
                    def _show_confirm():
                        try:
                            msg = QMessageBox(p)
                            msg.setIcon(QMessageBox.Question)
                            msg.setWindowTitle("Konfirmasi")
                            msg.setText("Konfirmasi: Kembali ke Menu Utama? Data yang sudah diisi akan direset.")
                            msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
                            msg.setDefaultButton(QMessageBox.No)
                            msg.setWindowModality(Qt.ApplicationModal)
                            ret = msg.exec_()
                            if ret == QMessageBox.Yes:
                                try:
                                    p.reset_questionnaire()
                                except Exception:
                                    pass
                                try:
                                    parent = p.parent()
                                    if parent is not None:
                                        parent.setCurrentIndex(0)
                                except Exception:
                                    pass
                        except Exception:
                            pass
                    return _show_confirm
                try:
                    if hasattr(pg, 'btnHome'):
                        try:
                            pg.btnHome.clicked.disconnect()
                        except Exception:
                            pass
                        pg.btnHome.clicked.connect(_make_show_confirm(pg))
                except Exception:
                    pass
        except Exception:
            pass

        self.addWidget(self.menu)
        self.addWidget(self.page1)
        self.addWidget(self.page2)

    def switch_page(self, index):
        self.setCurrentIndex(index)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet("""
        QWidget { background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #0f1724, stop:1 #071021); color: #e6f0ff; font-family: "Segoe UI"; }
        #card { background: rgba(255,255,255,0.04); border-radius: 14px; }
        #helpPanel { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 rgba(32,36,60,0.7), stop:1 rgba(6,10,20,0.6)); border-left: 4px solid qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #6a11cb, stop:1 #2575fc); border-radius: 12px; }
        #helpPanel QLabel { color: #cfe8ff; }
        #helpPanel QScrollBar:vertical{ background: transparent; width: 10px; }
        #helpPanel QScrollBar::handle:vertical{ background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #6a11cb, stop:1 #2575fc); border-radius:5px; }
        QPushButton {
        outline: none;border: none; }
        QRadioButton { outline: none; }
    """)
    window = stress()
    window.setWindowTitle("Stress Detection")
    window.resize(900, 700)
    window.setMinimumSize(600, 500)
    window.show()
    sys.exit(app.exec_())