from PySide6.QtCore import QTimer, Signal, QPropertyAnimation, QEasingCurve
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget, QHBoxLayout
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QScreen
from PySide6.QtWidgets import QApplication

class RSVPWidget(QWidget):
    reading_finished = Signal()
    word_changed = Signal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.words = []
        self.current_index = 0
        self.wpm = 250  # words per minute
        self.is_playing = False
        self.words_to_show = 3  # Default number of words to show
        
        self.setup_ui()
        self.setup_timer()
        self.calculate_words_to_show()
        
    def setup_ui(self):
        layout = QVBoxLayout()
        
        # Container for word display
        self.words_container = QWidget()
        self.words_layout = QHBoxLayout(self.words_container)
        self.words_layout.setContentsMargins(20, 20, 20, 20)
        self.words_layout.setSpacing(8)
        
        self.word_labels = []
        
        # Initially create labels for maximum possible words (5)
        for i in range(5):
            label = QLabel()
            label.setAlignment(Qt.AlignCenter)
            
            font = QFont()
            font.setPointSize(36)
            font.setBold(True)
            label.setFont(font)
            
            label.hide()  # Initially hidden
            self.word_labels.append(label)
            self.words_layout.addWidget(label)
        
        # Style the container
        self.words_container.setStyleSheet("""
            QWidget {
                background-color: #2a2a2a;
                border: 2px solid #555555;
                border-radius: 10px;
                min-height: 120px;
            }
            QLabel {
                color: white;
                background-color: transparent;
                border: none;
                padding: 10px;
            }
        """)
        
        # Set initial message
        self.set_message("Select an EPUB to start reading")
        
        layout.addWidget(self.words_container)
        self.setLayout(layout)
        
    def resizeEvent(self, event):
        super().resizeEvent(event)
        # Recalculate words to show when widget is resized
        old_words_to_show = self.words_to_show
        self.calculate_words_to_show()
        # Update display if word count changed
        if old_words_to_show != self.words_to_show and self.words:
            self.update_word_display()
        
    def setup_timer(self):
        self.timer = QTimer()
        self.timer.timeout.connect(self.show_next_word)
    
    def calculate_words_to_show(self, current_word_length=None):
        # Use the actual widget width instead of screen width
        widget_width = self.width()
        if widget_width == 0:  # Widget not shown yet, use a default
            widget_width = 800
            
        # Base number of words based on widget width
        if widget_width >= 1200:
            base_words = 5
        elif widget_width >= 800:
            base_words = 3
        else:
            base_words = 1
            
        # Adjust based on current word length if provided
        if current_word_length is not None:
            if current_word_length > 12:  # Very long word
                self.words_to_show = 1
            elif current_word_length > 8:  # Long word
                self.words_to_show = min(base_words, 3)
            elif current_word_length > 6:  # Medium word
                self.words_to_show = min(base_words, 5)
            else:  # Short word
                self.words_to_show = base_words
        else:
            self.words_to_show = base_words
            
        # Ensure it's always odd
        if self.words_to_show % 2 == 0:
            self.words_to_show += 1
    
    def set_message(self, message):
        # Hide all labels first
        for label in self.word_labels:
            label.hide()
        
        # Show only the center label with the message
        center_index = 2  # Middle label (index 2 of 5 labels)
        self.word_labels[center_index].setText(message)
        self.word_labels[center_index].show()
    
    def update_word_display(self):
        if not self.words or self.current_index >= len(self.words):
            return
        
        # Recalculate words to show based on current word length
        current_word = self.words[self.current_index]
        current_word_length = len(current_word)
        self.calculate_words_to_show(current_word_length)
        
        # Calculate the range of words to display
        center_offset = self.words_to_show // 2
        start_index = max(0, self.current_index - center_offset)
        end_index = min(len(self.words), start_index + self.words_to_show)
        
        # Adjust start_index if we're near the end
        if end_index - start_index < self.words_to_show and end_index == len(self.words):
            start_index = max(0, end_index - self.words_to_show)
        
        # Hide all labels first
        for label in self.word_labels:
            label.hide()
        
        # Calculate which labels to use (center them in the available 5 labels)
        label_start = (5 - self.words_to_show) // 2
        
        # Display words
        for i in range(self.words_to_show):
            word_index = start_index + i
            label_index = label_start + i
            
            if word_index < len(self.words) and label_index < len(self.word_labels):
                word = self.words[word_index]
                label = self.word_labels[label_index]
                label.setText(word)
                label.show()
                
                # Highlight the center word in red
                if word_index == self.current_index:
                    label.setStyleSheet("""
                        QLabel {
                            color: #ff4444;
                            background-color: transparent;
                            border: none;
                            padding: 10px;
                            font-weight: bold;
                        }
                    """)
                else:
                    label.setStyleSheet("""
                        QLabel {
                            color: white;
                            background-color: transparent;
                            border: none;
                            padding: 10px;
                        }
                    """)
        
    def set_words(self, words):
        self.words = words
        self.current_index = 0
        if words:
            self.update_word_display()
            self.word_changed.emit(words[0])
        
    def set_wpm(self, wpm):
        self.wpm = max(50, min(1000, wpm))  # Clamp between 50-1000 WPM
        if self.is_playing:
            self.timer.stop()
            self.timer.start(self.get_interval())
            
    def get_interval(self):
        base_interval = int(60000 / self.wpm)  # Convert WPM to milliseconds
        
        # Adjust interval based on current word length
        if self.words and self.current_index < len(self.words):
            current_word = self.words[self.current_index]
            word_length = len(current_word)
            
            # Longer words get more time
            if word_length > 12:  # Very long word
                multiplier = 2.0
            elif word_length > 8:  # Long word
                multiplier = 1.5
            elif word_length > 6:  # Medium word
                multiplier = 1.2
            elif word_length < 4:  # Short word
                multiplier = 0.8
            else:  # Normal word
                multiplier = 1.0
                
            return int(base_interval * multiplier)
        
        return base_interval
    
    def play(self):
        if not self.words or self.current_index >= len(self.words):
            return
            
        self.is_playing = True
        self.timer.start(self.get_interval())
        
    def pause(self):
        self.is_playing = False
        self.timer.stop()
        
    def stop(self):
        self.is_playing = False
        self.timer.stop()
        self.current_index = 0
        if self.words:
            self.update_word_display()
            self.word_changed.emit(self.words[0])
            
    def show_next_word(self):
        if self.current_index < len(self.words) - 1:
            self.current_index += 1
            self.update_word_display()
            current_word = self.words[self.current_index]
            self.word_changed.emit(current_word)
            
            # Restart timer with new interval based on new word length
            if self.is_playing:
                self.timer.stop()
                self.timer.start(self.get_interval())
        else:
            self.pause()
            self.reading_finished.emit()
            
    def show_previous_word(self):
        if self.current_index > 0:
            self.current_index -= 1
            self.update_word_display()
            current_word = self.words[self.current_index]
            self.word_changed.emit(current_word)
            
    def get_progress(self):
        if not self.words:
            return 0.0
        return (self.current_index / len(self.words)) * 100
    
    def set_position(self, position):
        if 0 <= position < len(self.words):
            self.current_index = position
            self.update_word_display()
            current_word = self.words[self.current_index]
            self.word_changed.emit(current_word)