import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout
from PyQt5.QtGui import QIcon
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SecureScan")
        self.setGeometry(700, 300, 900, 900)
        self.setWindowIcon(QIcon("for learning/photo.png"))

        label = QLabel("Hello World", self)
        label.setGeometry(0, 0, 500, 100)
        label.setFont(QFont("Arial", 20))
        label.setStyleSheet("color: #030302;"
                            "background-color: #ffff2e;"
                            "font-weight: bold;"
                            "font-style: italic;"
                            "text-decoration: underline;")
        #label.setAlignment(Qt.AlignTop) # VERTICALY TOP
        #label.setAlignment(Qt.AlignBottom) # VERTICALY BUTTOM 
        #label.setAlignment(Qt.AlignVCenter) # VERTICALY CENTER 
    
        #label.setAlignment(Qt.AlignRight) # HORIZONTALLY RIGHT
        #label.setAlignment(Qt.AlignLeft) # HORIZONTALLY Left
        #label.setAlignment(Qt.AlignHCenter) # HORIZOUTALLY CENTER 

        #label.setAlignment(Qt.AlignHCenter | Qt.AlignBottom)
        label.setAlignment(Qt.AlignCenter)

        label2 = QLabel(self)
        label2.setGeometry(200, 0, 600, 600)

        pixmap = QPixmap("for learning/photo.png")
        label2.setPixmap(pixmap)

        label2.setScaledContents(True)

        label2.setGeometry(0,
                           0,
                           self.width(),
                           self.height())

def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()