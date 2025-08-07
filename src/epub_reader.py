import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup
import re

class EPUBReader:
    def __init__(self, epub_path):
        self.epub_path = epub_path
        self.book = None
        self.words = []
        self.current_word_index = 0
        
    def load_epub(self):
        try:
            self.book = epub.read_epub(self.epub_path)
            self._extract_text()
            return True
        except Exception as e:
            print(f"Error loading EPUB: {e}")
            return False
    
    def _extract_text(self):
        self.words = []
        
        for item in self.book.get_items():
            if item.get_type() == ebooklib.ITEM_DOCUMENT:
                soup = BeautifulSoup(item.get_content(), 'html.parser')
                text = soup.get_text()
                
                words = re.findall(r'\b\w+\b', text)
                self.words.extend(words)
        
        self.current_word_index = 0
    
    def get_next_word(self):
        if self.current_word_index < len(self.words):
            word = self.words[self.current_word_index]
            self.current_word_index += 1
            return word
        return None
    
    def get_previous_word(self):
        if self.current_word_index > 1:
            self.current_word_index -= 2
            return self.get_next_word()
        return None
    
    def reset(self):
        self.current_word_index = 0
    
    def get_progress(self):
        if len(self.words) == 0:
            return 0.0
        return (self.current_word_index / len(self.words)) * 100
    
    def get_total_words(self):
        return len(self.words)
    
    def get_current_position(self):
        return self.current_word_index