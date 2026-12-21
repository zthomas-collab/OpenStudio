import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from studio import QApplication, QFileDialog, QImage, QPushButton, Studio


class StudioTest(unittest.TestCase):
    def test_edit_and_export(self):
        app = QApplication.instance() or QApplication([])
        window = Studio()
        window.show()
        app.processEvents()
        previous = window.image
        for edit in (lambda: window.fields[1].setText("Aspen"),
                     lambda: window.size_slider.setValue(82),
                     lambda: next(b for b in window.findChildren(QPushButton)
                                  if b.text() == "Clay").click()):
            edit()
            self.assertNotEqual(window.image, previous)
            previous = window.image
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "poster"
            with patch.object(QFileDialog, "getSaveFileName", return_value=(str(target), "")):
                window.export()
            image = QImage(str(target)+".png")
            self.assertEqual((image.width(),image.height()),(1200,1500))
            self.assertEqual(image,window.image)
        window.close()
