from PyQt5.QtWidgets import QTextEdit, QWidget
from PyQt5.QtGui import QFont, QColor, QTextCursor, QTextCharFormat, QPalette
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from typing import Optional


class HighlightTextEdit(QTextEdit):
    position_changed = pyqtSignal(int, int)
    
    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        
        self._highlight_start = -1
        self._highlight_length = 0
        self._highlight_color = QColor(255, 255, 0, 100)
        
        self._setup_ui()
        self._setup_format()
    
    def _setup_ui(self):
        font = QFont("Microsoft YaHei", 12)
        self.setFont(font)
        
        self.setStyleSheet("""
            QTextEdit {
                background-color: #FAFAFA;
                border: 1px solid #E0E0E0;
                border-radius: 4px;
                padding: 10px;
                selection-background-color: #2196F3;
            }
        """)
        
        self.setLineWrapMode(QTextEdit.WidgetWidth)
        self.setAcceptRichText(False)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    
    def _setup_format(self):
        self._highlight_format = QTextCharFormat()
        self._highlight_format.setBackground(self._highlight_color)
        self._highlight_format.setFontUnderline(True)
        self._highlight_format.setUnderlineColor(QColor(255, 100, 100))
        self._highlight_format.setUnderlineStyle(QTextCharFormat.SingleUnderline)
    
    def set_highlight_color(self, color: QColor):
        self._highlight_color = color
        self._highlight_format.setBackground(color)
    
    def highlight_position(self, start: int, length: int):
        if self._highlight_start >= 0:
            self._clear_highlight()
        
        self._highlight_start = start
        self._highlight_length = length
        
        if start >= 0 and length > 0:
            self._apply_highlight(start, length)
            self._scroll_to_position(start)
        
        self.position_changed.emit(start, length)
    
    def _clear_highlight(self):
        if self._highlight_start < 0:
            return
        
        cursor = self.textCursor()
        cursor.setPosition(self._highlight_start)
        cursor.movePosition(QTextCursor.Right, QTextCursor.KeepAnchor, self._highlight_length)
        
        normal_format = QTextCharFormat()
        normal_format.clearBackground()
        normal_format.clearUnderline()
        cursor.setCharFormat(normal_format)
        
        self._highlight_start = -1
        self._highlight_length = 0
    
    def _apply_highlight(self, start: int, length: int):
        cursor = self.textCursor()
        cursor.setPosition(start)
        cursor.movePosition(QTextCursor.Right, QTextCursor.KeepAnchor, length)
        cursor.setCharFormat(self._highlight_format)
    
    def _scroll_to_position(self, position: int):
        cursor = self.textCursor()
        cursor.setPosition(position)
        self.setTextCursor(cursor)
        
        rect = self.cursorRect(cursor)
        self.ensureCursorVisible()
    
    def clear_all_highlights(self):
        self._clear_highlight()
        
        cursor = self.textCursor()
        cursor.select(QTextCursor.Document)
        
        normal_format = QTextCharFormat()
        normal_format.clearBackground()
        normal_format.clearUnderline()
        cursor.setCharFormat(normal_format)
    
    def load_text(self, text: str):
        self._clear_highlight()
        self.setPlainText(text)
        self.moveCursor(QTextCursor.Start)
    
    def get_text(self) -> str:
        return self.toPlainText()
    
    def get_current_position(self) -> int:
        return self.textCursor().position()
    
    def set_position(self, position: int):
        cursor = self.textCursor()
        cursor.setPosition(position)
        self.setTextCursor(cursor)
