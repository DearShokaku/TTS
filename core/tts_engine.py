import pyttsx3
import threading
from typing import Callable, Optional, List
from dataclasses import dataclass
import os
import tempfile
import wave
import struct


@dataclass
class VoiceInfo:
    id: str
    name: str
    languages: List[str]
    gender: str = "unknown"
    age: int = 0


class TTSEngine:
    def __init__(self):
        self._engine: Optional[pyttsx3.engine.Engine] = None
        self._is_initialized = False
        self._is_playing = False
        self._is_paused = False
        self._current_text = ""
        self._current_word_index = -1
        self._rate = 200
        self._volume = 1.0
        self._voice_id: Optional[str] = None
        
        self._play_thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        
        self.on_start: Optional[Callable] = None
        self.on_word: Optional[Callable[[int, int, str], None]] = None
        self.on_sentence: Optional[Callable[[int, int, str], None]] = None
        self.on_end: Optional[Callable] = None
        self.on_error: Optional[Callable[[str], None]] = None
        
    def initialize(self) -> bool:
        try:
            self._engine = pyttsx3.init()
            self._is_initialized = True
            
            self._engine.connect('started-utterance', self._on_start_utterance)
            self._engine.connect('started-word', self._on_start_word)
            self._engine.connect('finished-utterance', self._on_finished_utterance)
            self._engine.connect('error', self._on_error)
            
            self._engine.setProperty('rate', self._rate)
            self._engine.setProperty('volume', self._volume)
            
            return True
        except Exception as e:
            if self.on_error:
                self.on_error(f"初始化TTS引擎失败: {str(e)}")
            return False
    
    def _on_start_utterance(self, name):
        self._is_playing = True
        self._is_paused = False
        if self.on_start:
            self.on_start()
    
    def _on_start_word(self, name, location, length):
        word = self._current_text[location:location+length] if location + length <= len(self._current_text) else ""
        self._current_word_index = location
        if self.on_word:
            self.on_word(location, length, word)
    
    def _on_finished_utterance(self, name, completed):
        self._is_playing = False
        self._is_paused = False
        if self.on_end:
            self.on_end()
    
    def _on_error(self, name, exception):
        if self.on_error:
            self.on_error(str(exception))
    
    def get_available_voices(self) -> List[VoiceInfo]:
        if not self._is_initialized:
            return []
        
        voices = []
        try:
            for voice in self._engine.getProperty('voices'):
                languages = []
                try:
                    languages = [str(lang) for lang in voice.languages]
                except:
                    pass
                
                voice_info = VoiceInfo(
                    id=voice.id,
                    name=voice.name,
                    languages=languages,
                    gender=voice.gender if hasattr(voice, 'gender') and voice.gender else "unknown",
                    age=voice.age if hasattr(voice, 'age') and voice.age else 0
                )
                voices.append(voice_info)
        except Exception as e:
            if self.on_error:
                self.on_error(f"获取语音列表失败: {str(e)}")
        
        return voices
    
    def set_voice(self, voice_id: str) -> bool:
        if not self._is_initialized:
            return False
        
        try:
            self._engine.setProperty('voice', voice_id)
            self._voice_id = voice_id
            return True
        except Exception as e:
            if self.on_error:
                self.on_error(f"设置语音失败: {str(e)}")
            return False
    
    def get_rate(self) -> int:
        return self._rate
    
    def set_rate(self, rate: int) -> bool:
        if not self._is_initialized:
            self._rate = max(50, min(500, rate))
            return False
        
        try:
            self._rate = max(50, min(500, rate))
            self._engine.setProperty('rate', self._rate)
            return True
        except Exception as e:
            if self.on_error:
                self.on_error(f"设置语速失败: {str(e)}")
            return False
    
    def get_volume(self) -> float:
        return self._volume
    
    def set_volume(self, volume: float) -> bool:
        if not self._is_initialized:
            self._volume = max(0.0, min(1.0, volume))
            return False
        
        try:
            self._volume = max(0.0, min(1.0, volume))
            self._engine.setProperty('volume', self._volume)
            return True
        except Exception as e:
            if self.on_error:
                self.on_error(f"设置音量失败: {str(e)}")
            return False
    
    def speak(self, text: str) -> bool:
        if not self._is_initialized:
            return False
        
        if not text or not text.strip():
            return False
        
        if self._is_playing:
            self.stop()
        
        self._current_text = text
        self._current_word_index = -1
        self._stop_event.clear()
        
        def _speak_task():
            try:
                self._engine.say(text)
                self._engine.runAndWait()
            except Exception as e:
                if self.on_error:
                    self.on_error(f"朗读失败: {str(e)}")
        
        self._play_thread = threading.Thread(target=_speak_task, daemon=True)
        self._play_thread.start()
        return True
    
    def pause(self):
        if self._is_playing and not self._is_paused:
            try:
                self._engine._proxy.Pause()
                self._is_paused = True
            except:
                pass
    
    def resume(self):
        if self._is_paused:
            try:
                self._engine._proxy.Resume()
                self._is_paused = False
            except:
                pass
    
    def stop(self):
        self._stop_event.set()
        if self._is_playing:
            try:
                self._engine.stop()
            except:
                pass
        self._is_playing = False
        self._is_paused = False
    
    def save_to_file(self, text: str, filepath: str) -> bool:
        if not self._is_initialized:
            return False
        
        if not text or not text.strip():
            return False
        
        try:
            self._engine.save_to_file(text, filepath)
            self._engine.runAndWait()
            return os.path.exists(filepath)
        except Exception as e:
            if self.on_error:
                self.on_error(f"保存文件失败: {str(e)}")
            return False
    
    def is_playing(self) -> bool:
        return self._is_playing
    
    def is_paused(self) -> bool:
        return self._is_paused
    
    def get_current_position(self) -> int:
        return self._current_word_index
    
    def shutdown(self):
        self.stop()
        if self._play_thread and self._play_thread.is_alive():
            self._play_thread.join(timeout=2.0)
        
        if self._engine:
            try:
                self._engine.endLoop()
            except:
                pass
            self._engine = None
        
        self._is_initialized = False
