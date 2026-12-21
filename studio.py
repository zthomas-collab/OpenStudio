"""OpenStudio woodland poster designer."""
import math
import random
import sys
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QIcon, QImage, QPainter, QPixmap, QPolygonF
from PySide6.QtWidgets import (QApplication, QFileDialog, QHBoxLayout, QLabel,
    QLineEdit, QMessageBox, QPushButton, QSlider, QVBoxLayout, QWidget)

THEMES = {
    "Cedar": "f6e8c9 d57b46 deb081 a69c69 637852 34594a 163e35",
    "Clay": "fbe8d2 c35b35 e5b487 c7845f 9e5540 763e35 422e29",
    "Dusk": "ede4d8 d88763 d3aba0 9d929e 646e83 405268 233447",
}
CENTER = Qt.AlignmentFlag.AlignCenter


def pine(p, x, y, h, color):
    p.setBrush(color)
    p.setPen(Qt.PenStyle.NoPen)
    p.drawRect(QRectF(x-h*.018, y-h*.4, h*.036, h*.41))
    for i in range(5):
        w = h*(.085+.025*i)
        top = y-h+i*.13*h
        base = top+h*.38
        p.drawPolygon(QPolygonF([QPointF(x, top), QPointF(x+w, base),
                                 QPointF(x, base-h*.05), QPointF(x-w, base)]))


def poster(lines, theme, size):
    sky, sun, *layers = [QColor('#'+v) for v in THEMES[theme].split()]
    img = QImage(1200, 1500, QImage.Format.Format_RGB32)
    img.fill(sky)
    rng = random.Random(42)
    with QPainter(img) as p:
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(sun)
        p.drawEllipse(QPointF(793, 700), 155, 155)
        for i, color in enumerate(layers):
            def ridge(x):
                return (744 + 137*i + 96*math.sin(x/237+i*2.2)
                        + 26*math.sin(x/77+i) + 8*math.sin(x/29))
            edge = [QPointF(x, ridge(x)+rng.uniform(-4, 4)) for x in range(0,1201,4)]
            p.setBrush(color)
            p.drawPolygon(QPolygonF(edge+[QPointF(1200,1500), QPointF(0,1500)]))
            if i:
                for x in range(0, 1201, 4*i):
                    pine(p, x, ridge(x)+10, rng.uniform(12, 26)*i, color)
        for x, h in [(30,545),(150,420),(241,276),(978,360),(1090,530),(1180,670)]:
            pine(p,x,1430,h,layers[-1])
        for _ in range(38000):
            p.fillRect(rng.randrange(1200),rng.randrange(1500),3,3,
                       QColor(255,244,213,17) if rng.random()<.5 else QColor(53,31,14,14))
        for i, (line, y, px) in enumerate(zip(lines,[142,318,463],[30,size,37])):
            font = QFont("DejaVu Serif" if i==1 else "DejaVu Sans")
            font.setPixelSize(px)
            if i==0:
                font.setBold(True)
                font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing,7)
            p.setFont(font)
            p.setPen(layers[-1])
            p.save()
            p.translate(600,y)
            scale = min(1,1060/max(1,p.fontMetrics().horizontalAdvance(line)))
            p.scale(scale,scale)
            p.drawText(QRectF(-30000,-130,60000,260),CENTER,line)
            p.restore()
    return img


class Studio(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("OpenStudio  ·  Woodland poster")
        self.resize(1080, 800)
        self.setMinimumSize(840,650)
        icon = QPixmap(64,64)
        icon.fill(QColor("#193e32"))
        with QPainter(icon) as p:
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            pine(p,32,58,54,QColor("#edbc80"))
        self.setWindowIcon(QIcon(icon))
        self.setStyleSheet("""
        QWidget {background:#e7e4d9;color:#213e32;font:14px 'DejaVu Sans'}
        #bar, #bar QLabel {background:#193e32;color:#fff7e4}
        #panel, #panel QLabel {background:#fbf8ef}
        #brand {font:bold 23px 'DejaVu Serif'}
        #heading {font:26px 'DejaVu Serif'}
        #small {font:bold 11px 'DejaVu Sans';letter-spacing:2px;color:#805334}
        QLineEdit,QPushButton {background:#fffdf6;border:1px solid #c7c7b8;
          border-radius:7px;padding:10px}
        QSlider {min-height:24px;background:#fbf8ef}
        QSlider::groove:horizontal {height:5px;background:#c7c7b8}
        QSlider::sub-page:horizontal {background:#34594a}
        QSlider::handle:horizontal {width:17px;margin:-6px 0;background:#a1542d;border-radius:8px}
        QPushButton:hover {background:#ede6d4}
        QPushButton:checked {background:#284b3e;color:white}
        #export {background:#f0bc83;border:none;font-weight:bold;padding:12px 22px}
        #export:hover {background:#ffd29c}
        QLineEdit:focus,QPushButton:focus {border:2px solid #b66b39}
        """)
        root = QVBoxLayout(self)
        root.setContentsMargins(0,0,0,0)
        root.setSpacing(0)
        bar = QWidget(objectName="bar")
        row = QHBoxLayout(bar)
        row.setContentsMargins(24,14,26,14)
        mark = QLabel()
        mark.setPixmap(icon.scaled(38,38))
        row.addWidget(mark)
        row.addWidget(QLabel("OpenStudio",objectName="brand"))
        row.addStretch()
        export = QPushButton("Export PNG")
        export.setShortcut("Ctrl+Shift+S")
        export.clicked.connect(self.export)
        row.addWidget(export)
        export.setObjectName("export")
        root.addWidget(bar)
        body = QHBoxLayout()
        root.addLayout(body,1)
        panel = QWidget(objectName="panel")
        panel.setFixedWidth(336)
        body.addWidget(panel)
        controls = QVBoxLayout(panel)
        controls.setContentsMargins(26,30,26,26)
        controls.setSpacing(10)
        controls.addWidget(QLabel("POSTER DESIGN",objectName="small"))
        controls.addWidget(QLabel("Woodland",objectName="heading"))
        self.fields = []
        for label, value in zip(["Overline","Title","Subtitle"],
                                 ["FIELD NOTES   /   01","Into the Wild","A guide to the northern woods"]):
            field = QLineEdit(value)
            field.setMaxLength(64)
            field.setAccessibleName(label)
            field.textChanged.connect(self.render_poster)
            controls.addWidget(QLabel(label))
            controls.addWidget(field)
            self.fields.append(field)
        controls.addWidget(QLabel("Title size"))
        self.size_slider = QSlider(Qt.Orientation.Horizontal)
        self.size_slider.setAccessibleName("Title size")
        self.size_slider.setRange(56,170)
        self.size_slider.setValue(144)
        self.size_slider.valueChanged.connect(self.render_poster)
        controls.addWidget(self.size_slider)
        controls.addSpacing(14)
        controls.addWidget(QLabel("COLOR PALETTE",objectName="small"))
        choices = QHBoxLayout()
        controls.addLayout(choices)
        self.theme = "Cedar"
        for name, colors in THEMES.items():
            button = QPushButton(name)
            button.setCheckable(True)
            button.setAutoExclusive(True)
            button.setChecked(name==self.theme)
            swatch = QPixmap(16,16)
            swatch.fill(QColor("#"+colors.split()[3]))
            button.setIcon(QIcon(swatch))
            button.clicked.connect(lambda checked, n=name:self.select(n))
            choices.addWidget(button)
        controls.addStretch()
        controls.addWidget(QLabel("1200 × 1500 px   ·   4∶5"))
        self.canvas = QLabel(alignment=CENTER)
        self.canvas.setMinimumSize(1,1)
        self.canvas.setSizePolicy(self.canvas.sizePolicy().Policy.Ignored,
                                  self.canvas.sizePolicy().Policy.Ignored)
        body.addWidget(self.canvas,1)
        self.render_poster()

    def select(self,name):
        self.theme = name
        self.render_poster()

    def render_poster(self):
        self.image = poster([f.text() for f in self.fields],self.theme,self.size_slider.value())
        self.preview()

    def resizeEvent(self,event):
        super().resizeEvent(event)
        self.preview()

    def preview(self):
        self.canvas.setPixmap(QPixmap.fromImage(self.image).scaled(
            max(1,self.canvas.width()-70),max(1,self.canvas.height()-70),
            Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))

    def export(self):
        filename,_ = QFileDialog.getSaveFileName(self,"Export poster","Woodland.png","PNG (*.png)")
        if not filename:
            return
        if not filename.lower().endswith(".png"):
            filename += ".png"
            if Path(filename).exists() and QMessageBox.question(
                    self,"Replace image?",f"Replace {filename}?") != QMessageBox.StandardButton.Yes:
                return
        if not self.image.save(filename,"PNG"):
            QMessageBox.warning(self,"Export failed","Choose a writable folder and try again.")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Studio()
    window.show()
    if "--smoke" in sys.argv:
        app.processEvents()
        sys.exit(0 if window.grab().save("studio-preview.png") else 1)
    sys.exit(app.exec())
