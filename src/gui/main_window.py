from PySide6.QtWidgets import (QMainWindow, QVBoxLayout, QHBoxLayout, 
                               QWidget, QPushButton, QSlider, QLabel, 
                               QFileDialog, QProgressBar, QSpinBox, QMessageBox)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QAction, QKeySequence
from src.epub_reader import EPUBReader
from src.rsvp_widget import RSVPWidget
import os

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.epub_reader = None
        self.setWindowTitle("RSVP Ebook Reader")
        self.setGeometry(100, 100, 800, 600)
        
        self.setup_ui()
        self.setup_menu()
        self.setup_shortcuts()
        
    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout()
        
        # RSVP display widget
        self.rsvp_widget = RSVPWidget()
        self.rsvp_widget.reading_finished.connect(self.on_reading_finished)
        self.rsvp_widget.word_changed.connect(self.update_progress)
        layout.addWidget(self.rsvp_widget)
        
        # Controls layout
        controls_layout = QVBoxLayout()
        
        # File controls
        file_layout = QHBoxLayout()
        self.open_button = QPushButton("Open EPUB")
        self.open_button.clicked.connect(self.open_file)
        file_layout.addWidget(self.open_button)
        
        self.file_label = QLabel("No file loaded")
        file_layout.addWidget(self.file_label)
        file_layout.addStretch()
        
        controls_layout.addLayout(file_layout)
        
        # Playback controls
        playback_layout = QHBoxLayout()
        
        self.play_button = QPushButton("Play")
        self.play_button.clicked.connect(self.toggle_playback)
        self.play_button.setEnabled(False)
        playback_layout.addWidget(self.play_button)
        
        self.stop_button = QPushButton("Stop")
        self.stop_button.clicked.connect(self.stop_reading)
        self.stop_button.setEnabled(False)
        playback_layout.addWidget(self.stop_button)
        
        self.prev_button = QPushButton("Previous")
        self.prev_button.clicked.connect(self.previous_word)
        self.prev_button.setEnabled(False)
        playback_layout.addWidget(self.prev_button)
        
        self.next_button = QPushButton("Next")
        self.next_button.clicked.connect(self.next_word)
        self.next_button.setEnabled(False)
        playback_layout.addWidget(self.next_button)
        
        playback_layout.addStretch()
        controls_layout.addLayout(playback_layout)
        
        # Speed controls
        speed_layout = QHBoxLayout()
        speed_layout.addWidget(QLabel("Speed (WPM):"))
        
        self.speed_spinbox = QSpinBox()
        self.speed_spinbox.setMinimum(50)
        self.speed_spinbox.setMaximum(1000)
        self.speed_spinbox.setValue(250)
        self.speed_spinbox.setSuffix(" WPM")
        self.speed_spinbox.valueChanged.connect(self.update_speed)
        speed_layout.addWidget(self.speed_spinbox)
        
        self.speed_slider = QSlider(Qt.Horizontal)
        self.speed_slider.setMinimum(50)
        self.speed_slider.setMaximum(1000)
        self.speed_slider.setValue(250)
        self.speed_slider.valueChanged.connect(self.update_speed_from_slider)
        speed_layout.addWidget(self.speed_slider)
        
        speed_layout.addStretch()
        controls_layout.addLayout(speed_layout)
        
        # Progress bar
        progress_layout = QHBoxLayout()
        progress_layout.addWidget(QLabel("Progress:"))
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        progress_layout.addWidget(self.progress_bar)
        
        self.word_count_label = QLabel("0 / 0")
        progress_layout.addWidget(self.word_count_label)
        
        controls_layout.addLayout(progress_layout)
        
        layout.addLayout(controls_layout)
        central_widget.setLayout(layout)
        
    def setup_menu(self):
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("File")
        
        open_action = QAction("Open EPUB", self)
        open_action.setShortcut(QKeySequence("Ctrl+O"))
        open_action.triggered.connect(self.open_file)
        file_menu.addAction(open_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("Exit", self)
        exit_action.setShortcut(QKeySequence("Ctrl+Q"))
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Reading menu
        reading_menu = menubar.addMenu("Reading")
        
        play_action = QAction("Play/Pause", self)
        play_action.setShortcut(QKeySequence("Space"))
        play_action.triggered.connect(self.toggle_playback)
        reading_menu.addAction(play_action)
        
        stop_action = QAction("Stop", self)
        stop_action.setShortcut(QKeySequence("Escape"))
        stop_action.triggered.connect(self.stop_reading)
        reading_menu.addAction(stop_action)
        
        reading_menu.addSeparator()
        
        prev_action = QAction("Previous Word", self)
        prev_action.setShortcut(QKeySequence("Left"))
        prev_action.triggered.connect(self.previous_word)
        reading_menu.addAction(prev_action)
        
        next_action = QAction("Next Word", self)
        next_action.setShortcut(QKeySequence("Right"))
        next_action.triggered.connect(self.next_word)
        reading_menu.addAction(next_action)
        
    def setup_shortcuts(self):
        # Additional keyboard shortcuts are handled by menu actions
        pass
        
    def open_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, 
            "Open EPUB File", 
            "", 
            "EPUB Files (*.epub);;All Files (*)"
        )
        
        if file_path:
            self.load_epub(file_path)
            
    def load_epub(self, file_path):
        self.epub_reader = EPUBReader(file_path)
        
        if self.epub_reader.load_epub():
            filename = os.path.basename(file_path)
            self.file_label.setText(f"Loaded: {filename}")
            
            # Set words in RSVP widget
            self.rsvp_widget.set_words(self.epub_reader.words)
            
            # Enable controls
            self.play_button.setEnabled(True)
            self.stop_button.setEnabled(True)
            self.prev_button.setEnabled(True)
            self.next_button.setEnabled(True)
            
            # Update progress display
            total_words = self.epub_reader.get_total_words()
            self.word_count_label.setText(f"0 / {total_words}")
            self.progress_bar.setMaximum(total_words)
            
            self.setWindowTitle(f"RSVP Ebook Reader - {filename}")
            
        else:
            QMessageBox.critical(self, "Error", "Failed to load EPUB file.")
            
    def toggle_playback(self):
        if not self.epub_reader:
            return
            
        if self.play_button.text() == "Play":
            self.rsvp_widget.play()
            self.play_button.setText("Pause")
        else:
            self.rsvp_widget.pause()
            self.play_button.setText("Play")
            
    def stop_reading(self):
        if not self.epub_reader:
            return
            
        self.rsvp_widget.stop()
        self.play_button.setText("Play")
        self.update_progress()
        
    def previous_word(self):
        if not self.epub_reader:
            return
            
        self.rsvp_widget.show_previous_word()
        
    def next_word(self):
        if not self.epub_reader:
            return
            
        self.rsvp_widget.show_next_word()
        
    def update_speed(self, value):
        self.speed_slider.setValue(value)
        self.rsvp_widget.set_wpm(value)
        
    def update_speed_from_slider(self, value):
        self.speed_spinbox.setValue(value)
        self.rsvp_widget.set_wpm(value)
        
    def update_progress(self, word=None):
        if not self.epub_reader:
            return
            
        progress = self.rsvp_widget.get_progress()
        current_pos = self.rsvp_widget.current_index
        total_words = len(self.rsvp_widget.words)
        
        self.progress_bar.setValue(int(progress))
        self.word_count_label.setText(f"{current_pos} / {total_words}")
        
    def on_reading_finished(self):
        self.play_button.setText("Play")
        QMessageBox.information(self, "Reading Complete", "You have finished reading the book!")
        
    def keyPressEvent(self, event):
        # Handle additional key events if needed
        super().keyPressEvent(event)