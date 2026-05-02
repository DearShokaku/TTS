from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QMenuBar, QMenu, QStatusBar, QFileDialog, QMessageBox,
    QSplitter, QAction
)
from PyQt5.QtCore import Qt, pyqtSignal, QObject, QThread
from PyQt5.QtGui import QKeySequence
from typing import Optional
import os

from core import TTSEngine
from .text_editor import HighlightTextEdit
from .control_panel import ControlPanel


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self._tts_engine = TTSEngine()
        self._current_file: Optional[str] = None
        
        self._setup_ui()
        self._setup_menu()
        self._setup_statusbar()
        self._connect_signals()
        self._initialize_engine()
    
    def _setup_ui(self):
        self.setWindowTitle("TTS 文本转语音朗读器")
        self.setMinimumSize(900, 600)
        self.resize(1200, 700)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        splitter = QSplitter(Qt.Horizontal)
        
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(10, 10, 10, 10)
        
        self._text_editor = HighlightTextEdit()
        left_layout.addWidget(self._text_editor)
        
        splitter.addWidget(left_widget)
        
        self._control_panel = ControlPanel()
        self._control_panel.setMinimumWidth(300)
        self._control_panel.setMaximumWidth(400)
        splitter.addWidget(self._control_panel)
        
        splitter.setSizes([800, 350])
        
        main_layout.addWidget(splitter)
        
        self.setStyleSheet("""
            QMainWindow {
                background-color: #F5F5F5;
            }
            QMenuBar {
                background-color: #FFFFFF;
                border-bottom: 1px solid #E0E0E0;
                padding: 2px;
            }
            QMenuBar::item {
                padding: 5px 10px;
                background-color: transparent;
            }
            QMenuBar::item:selected {
                background-color: #E3F2FD;
            }
            QMenu {
                background-color: #FFFFFF;
                border: 1px solid #E0E0E0;
            }
            QMenu::item {
                padding: 5px 30px;
            }
            QMenu::item:selected {
                background-color: #2196F3;
                color: white;
            }
            QMenu::item:disabled {
                color: #9E9E9E;
            }
            QStatusBar {
                background-color: #FFFFFF;
                border-top: 1px solid #E0E0E0;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #BDBDBD;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
    
    def _setup_menu(self):
        menubar = self.menuBar()
        
        file_menu = menubar.addMenu("文件(&F)")
        
        open_action = QAction("打开文本文件(&O)", self)
        open_action.setShortcut(QKeySequence.Open)
        open_action.triggered.connect(self._open_file)
        file_menu.addAction(open_action)
        
        save_action = QAction("保存(&S)", self)
        save_action.setShortcut(QKeySequence.Save)
        save_action.triggered.connect(self._save_file)
        file_menu.addAction(save_action)
        
        save_as_action = QAction("另存为(&A)...", self)
        save_as_action.setShortcut(QKeySequence.SaveAs)
        save_as_action.triggered.connect(self._save_file_as)
        file_menu.addAction(save_as_action)
        
        file_menu.addSeparator()
        
        export_mp3_action = QAction("导出为MP3(&E)...", self)
        export_mp3_action.triggered.connect(self._export_mp3)
        file_menu.addAction(export_mp3_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("退出(&X)", self)
        exit_action.setShortcut(QKeySequence.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        edit_menu = menubar.addMenu("编辑(&E)")
        
        select_all_action = QAction("全选(&A)", self)
        select_all_action.setShortcut(QKeySequence.SelectAll)
        select_all_action.triggered.connect(self._text_editor.selectAll)
        edit_menu.addAction(select_all_action)
        
        copy_action = QAction("复制(&C)", self)
        copy_action.setShortcut(QKeySequence.Copy)
        copy_action.triggered.connect(self._text_editor.copy)
        edit_menu.addAction(copy_action)
        
        paste_action = QAction("粘贴(&P)", self)
        paste_action.setShortcut(QKeySequence.Paste)
        paste_action.triggered.connect(self._text_editor.paste)
        edit_menu.addAction(paste_action)
        
        clear_action = QAction("清空(&L)", self)
        clear_action.triggered.connect(self._text_editor.clear)
        edit_menu.addAction(clear_action)
        
        play_menu = menubar.addMenu("播放(&P)")
        
        play_action = QAction("播放/暂停(&Space)", self)
        play_action.setShortcut(Qt.Key_Space)
        play_action.triggered.connect(self._toggle_play_pause)
        play_menu.addAction(play_action)
        
        stop_action = QAction("停止(&Esc)", self)
        stop_action.setShortcut(Qt.Key_Escape)
        stop_action.triggered.connect(self._stop_playback)
        play_menu.addAction(stop_action)
        
        help_menu = menubar.addMenu("帮助(&H)")
        
        about_action = QAction("关于(&A)", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)
    
    def _setup_statusbar(self):
        self._statusbar = QStatusBar()
        self.setStatusBar(self._statusbar)
        self._statusbar.showMessage("就绪")
    
    def _connect_signals(self):
        self._control_panel.play_clicked.connect(self._start_playback)
        self._control_panel.pause_clicked.connect(self._pause_playback)
        self._control_panel.resume_clicked.connect(self._resume_playback)
        self._control_panel.stop_clicked.connect(self._stop_playback)
        self._control_panel.rate_changed.connect(self._on_rate_changed)
        self._control_panel.volume_changed.connect(self._on_volume_changed)
        self._control_panel.voice_changed.connect(self._on_voice_changed)
        self._control_panel.export_clicked.connect(self._export_mp3)
        
        self._tts_engine.on_start = self._on_tts_start
        self._tts_engine.on_word = self._on_tts_word
        self._tts_engine.on_end = self._on_tts_end
        self._tts_engine.on_error = self._on_tts_error
    
    def _initialize_engine(self):
        if self._tts_engine.initialize():
            voices = self._tts_engine.get_available_voices()
            self._control_panel.set_voices(voices)
            
            self._control_panel.set_rate(self._tts_engine.get_rate())
            self._control_panel.set_volume(self._tts_engine.get_volume())
            
            self._statusbar.showMessage("TTS引擎初始化成功")
        else:
            QMessageBox.critical(self, "错误", "TTS引擎初始化失败，请检查系统语音引擎是否正常。")
            self._statusbar.showMessage("TTS引擎初始化失败")
    
    def _open_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "打开文本文件",
            "",
            "文本文件 (*.txt);;所有文件 (*.*)"
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
            except UnicodeDecodeError:
                try:
                    with open(file_path, 'r', encoding='gbk') as f:
                        content = f.read()
                except Exception as e:
                    QMessageBox.warning(self, "错误", f"无法读取文件: {str(e)}")
                    return
            except Exception as e:
                QMessageBox.warning(self, "错误", f"无法读取文件: {str(e)}")
                return
            
            self._text_editor.load_text(content)
            self._current_file = file_path
            self._statusbar.showMessage(f"已打开: {os.path.basename(file_path)}")
    
    def _save_file(self):
        if self._current_file:
            try:
                content = self._text_editor.get_text()
                with open(self._current_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                self._statusbar.showMessage(f"已保存: {os.path.basename(self._current_file)}")
            except Exception as e:
                QMessageBox.warning(self, "错误", f"无法保存文件: {str(e)}")
        else:
            self._save_file_as()
    
    def _save_file_as(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "保存为",
            "",
            "文本文件 (*.txt);;所有文件 (*.*)"
        )
        
        if file_path:
            try:
                content = self._text_editor.get_text()
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                self._current_file = file_path
                self._statusbar.showMessage(f"已保存: {os.path.basename(file_path)}")
            except Exception as e:
                QMessageBox.warning(self, "错误", f"无法保存文件: {str(e)}")
    
    def _export_mp3(self):
        text = self._text_editor.get_text()
        if not text or not text.strip():
            QMessageBox.warning(self, "提示", "没有可导出的文本内容")
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "导出为MP3",
            "",
            "MP3文件 (*.mp3);;所有文件 (*.*)"
        )
        
        if file_path:
            if not file_path.lower().endswith('.mp3'):
                file_path += '.mp3'
            
            self._statusbar.showMessage("正在导出音频...")
            
            if self._tts_engine.save_to_file(text, file_path):
                self._statusbar.showMessage(f"已导出: {os.path.basename(file_path)}")
                QMessageBox.information(self, "成功", f"音频已成功导出到:\n{file_path}")
            else:
                self._statusbar.showMessage("导出失败")
                QMessageBox.warning(self, "错误", "导出音频失败")
    
    def _start_playback(self):
        text = self._text_editor.get_text()
        if not text or not text.strip():
            QMessageBox.warning(self, "提示", "没有可朗读的文本内容")
            return
        
        self._text_editor.clear_all_highlights()
        self._tts_engine.speak(text)
    
    def _pause_playback(self):
        self._tts_engine.pause()
        self._control_panel.set_paused(True)
    
    def _resume_playback(self):
        self._tts_engine.resume()
        self._control_panel.set_paused(False)
    
    def _stop_playback(self):
        self._tts_engine.stop()
        self._text_editor.clear_all_highlights()
        self._control_panel.set_playing(False)
        self._control_panel.set_paused(False)
    
    def _toggle_play_pause(self):
        if self._tts_engine.is_playing():
            if self._tts_engine.is_paused():
                self._resume_playback()
            else:
                self._pause_playback()
        else:
            self._start_playback()
    
    def _on_rate_changed(self, rate: int):
        self._tts_engine.set_rate(rate)
    
    def _on_volume_changed(self, volume: float):
        self._tts_engine.set_volume(volume)
    
    def _on_voice_changed(self, voice_id: str):
        self._tts_engine.set_voice(voice_id)
    
    def _on_tts_start(self):
        self._control_panel.set_playing(True)
        self._control_panel.set_paused(False)
        self._statusbar.showMessage("正在朗读...")
    
    def _on_tts_word(self, location: int, length: int, word: str):
        self._text_editor.highlight_position(location, length)
    
    def _on_tts_end(self):
        self._control_panel.set_playing(False)
        self._control_panel.set_paused(False)
        self._text_editor.clear_all_highlights()
        self._statusbar.showMessage("朗读完成")
    
    def _on_tts_error(self, error: str):
        self._control_panel.set_playing(False)
        self._control_panel.set_paused(False)
        self._statusbar.showMessage(f"错误: {error}")
        QMessageBox.warning(self, "错误", error)
    
    def _show_about(self):
        QMessageBox.about(
            self,
            "关于 TTS 朗读器",
            "<h3>TTS 文本转语音朗读器</h3>"
            "<p>版本 1.0</p>"
            "<p>基于 Python + PyQt5 + pyttsx3</p>"
            "<p>功能特性:</p>"
            "<ul>"
            "<li>支持导入TXT文本</li>"
            "<li>播放、暂停、停止控制</li>"
            "<li>语速和音量调节</li>"
            "<li>导出为MP3文件</li>"
            "<li>当前朗读位置高亮</li>"
            "</ul>"
        )
    
    def closeEvent(self, event):
        self._tts_engine.shutdown()
        event.accept()
