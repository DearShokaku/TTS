from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QSlider,
    QLabel, QComboBox, QGroupBox, QStyle, QSizePolicy
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
from typing import Optional, List
from core import VoiceInfo


class ControlPanel(QWidget):
    play_clicked = pyqtSignal()
    pause_clicked = pyqtSignal()
    resume_clicked = pyqtSignal()
    stop_clicked = pyqtSignal()
    rate_changed = pyqtSignal(int)
    volume_changed = pyqtSignal(float)
    voice_changed = pyqtSignal(str)
    export_clicked = pyqtSignal()
    
    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        
        self._is_playing = False
        self._is_paused = False
        
        self._setup_ui()
        self._connect_signals()
    
    def _setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(15)
        
        play_group = QGroupBox("播放控制")
        play_layout = QHBoxLayout(play_group)
        play_layout.setSpacing(10)
        
        self.btn_play = QPushButton("播放")
        self.btn_play.setMinimumHeight(35)
        self.btn_play.setStyleSheet(self._get_button_style("#4CAF50"))
        
        self.btn_pause = QPushButton("暂停")
        self.btn_pause.setMinimumHeight(35)
        self.btn_pause.setStyleSheet(self._get_button_style("#FF9800"))
        self.btn_pause.setEnabled(False)
        
        self.btn_resume = QPushButton("继续")
        self.btn_resume.setMinimumHeight(35)
        self.btn_resume.setStyleSheet(self._get_button_style("#2196F3"))
        self.btn_resume.setEnabled(False)
        self.btn_resume.setVisible(False)
        
        self.btn_stop = QPushButton("停止")
        self.btn_stop.setMinimumHeight(35)
        self.btn_stop.setStyleSheet(self._get_button_style("#F44336"))
        self.btn_stop.setEnabled(False)
        
        play_layout.addWidget(self.btn_play)
        play_layout.addWidget(self.btn_pause)
        play_layout.addWidget(self.btn_resume)
        play_layout.addWidget(self.btn_stop)
        
        main_layout.addWidget(play_group)
        
        settings_group = QGroupBox("语音设置")
        settings_layout = QVBoxLayout(settings_group)
        settings_layout.setSpacing(12)
        
        voice_layout = QHBoxLayout()
        lbl_voice = QLabel("语音:")
        lbl_voice.setFont(QFont("Microsoft YaHei", 10))
        voice_layout.addWidget(lbl_voice)
        
        self.cmb_voice = QComboBox()
        self.cmb_voice.setMinimumHeight(30)
        self.cmb_voice.setStyleSheet(self._get_combo_style())
        voice_layout.addWidget(self.cmb_voice, 1)
        
        settings_layout.addLayout(voice_layout)
        
        rate_layout = QHBoxLayout()
        lbl_rate = QLabel("语速:")
        lbl_rate.setFont(QFont("Microsoft YaHei", 10))
        rate_layout.addWidget(lbl_rate)
        
        self.lbl_rate_value = QLabel("200")
        self.lbl_rate_value.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))
        self.lbl_rate_value.setMinimumWidth(40)
        self.lbl_rate_value.setAlignment(Qt.AlignCenter)
        rate_layout.addWidget(self.lbl_rate_value)
        
        self.slider_rate = QSlider(Qt.Horizontal)
        self.slider_rate.setMinimum(50)
        self.slider_rate.setMaximum(500)
        self.slider_rate.setValue(200)
        self.slider_rate.setTickPosition(QSlider.TicksBelow)
        self.slider_rate.setTickInterval(50)
        rate_layout.addWidget(self.slider_rate, 1)
        
        settings_layout.addLayout(rate_layout)
        
        volume_layout = QHBoxLayout()
        lbl_volume = QLabel("音量:")
        lbl_volume.setFont(QFont("Microsoft YaHei", 10))
        volume_layout.addWidget(lbl_volume)
        
        self.lbl_volume_value = QLabel("100%")
        self.lbl_volume_value.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))
        self.lbl_volume_value.setMinimumWidth(40)
        self.lbl_volume_value.setAlignment(Qt.AlignCenter)
        volume_layout.addWidget(self.lbl_volume_value)
        
        self.slider_volume = QSlider(Qt.Horizontal)
        self.slider_volume.setMinimum(0)
        self.slider_volume.setMaximum(100)
        self.slider_volume.setValue(100)
        self.slider_volume.setTickPosition(QSlider.TicksBelow)
        self.slider_volume.setTickInterval(10)
        volume_layout.addWidget(self.slider_volume, 1)
        
        settings_layout.addLayout(volume_layout)
        
        main_layout.addWidget(settings_group)
        
        export_group = QGroupBox("导出")
        export_layout = QHBoxLayout(export_group)
        
        self.btn_export = QPushButton("导出为MP3")
        self.btn_export.setMinimumHeight(35)
        self.btn_export.setStyleSheet(self._get_button_style("#9C27B0"))
        export_layout.addWidget(self.btn_export)
        
        main_layout.addWidget(export_group)
        
        main_layout.addStretch()
    
    def _get_button_style(self, color: str) -> str:
        return f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 4px;
                padding: 5px 15px;
                font-size: 14px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {self._lighten_color(color)};
            }}
            QPushButton:pressed {{
                background-color: {self._darken_color(color)};
            }}
            QPushButton:disabled {{
                background-color: #9E9E9E;
            }}
        """
    
    def _get_combo_style(self) -> str:
        return """
            QComboBox {
                padding: 5px;
                border: 1px solid #BDBDBD;
                border-radius: 4px;
                background-color: white;
            }
            QComboBox:hover {
                border-color: #2196F3;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
            QComboBox QAbstractItemView {
                border: 1px solid #BDBDBD;
                selection-background-color: #2196F3;
            }
        """
    
    def _lighten_color(self, color: str) -> str:
        r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
        r = min(255, r + 30)
        g = min(255, g + 30)
        b = min(255, b + 30)
        return f"#{r:02x}{g:02x}{b:02x}"
    
    def _darken_color(self, color: str) -> str:
        r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
        r = max(0, r - 30)
        g = max(0, g - 30)
        b = max(0, b - 30)
        return f"#{r:02x}{g:02x}{b:02x}"
    
    def _connect_signals(self):
        self.btn_play.clicked.connect(self._on_play_clicked)
        self.btn_pause.clicked.connect(self._on_pause_clicked)
        self.btn_resume.clicked.connect(self._on_resume_clicked)
        self.btn_stop.clicked.connect(self._on_stop_clicked)
        self.btn_export.clicked.connect(self._on_export_clicked)
        
        self.slider_rate.valueChanged.connect(self._on_rate_changed)
        self.slider_volume.valueChanged.connect(self._on_volume_changed)
        self.cmb_voice.currentIndexChanged.connect(self._on_voice_changed)
    
    def _on_play_clicked(self):
        self.play_clicked.emit()
    
    def _on_pause_clicked(self):
        self.pause_clicked.emit()
    
    def _on_resume_clicked(self):
        self.resume_clicked.emit()
    
    def _on_stop_clicked(self):
        self.stop_clicked.emit()
    
    def _on_export_clicked(self):
        self.export_clicked.emit()
    
    def _on_rate_changed(self, value: int):
        self.lbl_rate_value.setText(str(value))
        self.rate_changed.emit(value)
    
    def _on_volume_changed(self, value: int):
        self.lbl_volume_value.setText(f"{value}%")
        self.volume_changed.emit(value / 100.0)
    
    def _on_voice_changed(self, index: int):
        if index >= 0:
            voice_id = self.cmb_voice.itemData(index)
            if voice_id:
                self.voice_changed.emit(voice_id)
    
    def set_voices(self, voices: List[VoiceInfo]):
        self.cmb_voice.blockSignals(True)
        self.cmb_voice.clear()
        
        for voice in voices:
            display_name = voice.name
            if voice.languages:
                lang_str = ", ".join(voice.languages)
                display_name += f" ({lang_str})"
            self.cmb_voice.addItem(display_name, voice.id)
        
        self.cmb_voice.blockSignals(False)
    
    def set_rate(self, rate: int):
        self.slider_rate.blockSignals(True)
        self.slider_rate.setValue(rate)
        self.lbl_rate_value.setText(str(rate))
        self.slider_rate.blockSignals(False)
    
    def set_volume(self, volume: float):
        value = int(volume * 100)
        self.slider_volume.blockSignals(True)
        self.slider_volume.setValue(value)
        self.lbl_volume_value.setText(f"{value}%")
        self.slider_volume.blockSignals(False)
    
    def set_playing(self, is_playing: bool):
        self._is_playing = is_playing
        self._update_buttons()
    
    def set_paused(self, is_paused: bool):
        self._is_paused = is_paused
        self._update_buttons()
    
    def _update_buttons(self):
        if self._is_playing:
            self.btn_play.setEnabled(False)
            self.btn_stop.setEnabled(True)
            
            if self._is_paused:
                self.btn_pause.setVisible(False)
                self.btn_pause.setEnabled(False)
                self.btn_resume.setVisible(True)
                self.btn_resume.setEnabled(True)
            else:
                self.btn_resume.setVisible(False)
                self.btn_resume.setEnabled(False)
                self.btn_pause.setVisible(True)
                self.btn_pause.setEnabled(True)
        else:
            self.btn_play.setEnabled(True)
            self.btn_pause.setEnabled(False)
            self.btn_pause.setVisible(True)
            self.btn_resume.setEnabled(False)
            self.btn_resume.setVisible(False)
            self.btn_stop.setEnabled(False)
