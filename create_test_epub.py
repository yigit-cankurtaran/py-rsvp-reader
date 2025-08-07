#!/usr/bin/env python3

import os
from ebooklib import epub

def create_test_epub():
    book = epub.EpubBook()
    
    # Set metadata
    book.set_identifier('sample-test-book-123')
    book.set_title('Sample RSVP Test Book')
    book.set_language('en')
    book.add_author('RSVP Reader Test')
    
    # Create chapter content
    chapter1_content = """
    <html>
    <head>
        <title>Chapter 1</title>
    </head>
    <body>
        <h1>Chapter 1: Introduction to RSVP Reading</h1>
        <p>Welcome to the world of Rapid Serial Visual Presentation! This revolutionary reading technique allows you to consume text at incredible speeds by presenting words one at a time in a fixed position.</p>
        <p>RSVP reading eliminates the need for eye movement across text, which is often the limiting factor in traditional reading speed. Instead of scanning left to right across lines of text, your eyes remain focused on a single point while words appear sequentially.</p>
        <p>Studies have shown that skilled readers can achieve reading speeds of 400 to 700 words per minute using RSVP techniques, compared to the average reading speed of 200 to 300 words per minute for traditional reading.</p>
        <p>The key to successful RSVP reading is finding the right pace that allows for comprehension while maintaining the rhythm. Start slowly and gradually increase your speed as you become more comfortable with the format.</p>
    </body>
    </html>
    """
    
    chapter2_content = """
    <html>
    <head>
        <title>Chapter 2</title>
    </head>
    <body>
        <h1>Chapter 2: Benefits of Speed Reading</h1>
        <p>Speed reading through RSVP offers numerous advantages for modern readers. In our information-rich world, the ability to process text quickly has become increasingly valuable.</p>
        <p>First, RSVP reading reduces subvocalization, the internal voice that reads along with you. This mental pronunciation of words is one of the primary factors that limits reading speed in traditional methods.</p>
        <p>Second, the fixed-point presentation eliminates regression, the unconscious habit of re-reading text. Since words appear and disappear automatically, readers must focus on comprehension in real-time.</p>
        <p>Third, RSVP reading can help improve concentration and focus. The rhythmic presentation of words creates a meditative quality that many readers find enhances their ability to absorb information.</p>
        <p>However, it's important to note that RSVP reading works best for certain types of content. Fiction, articles, and informational texts are ideal, while technical documents requiring careful analysis may benefit from traditional reading methods.</p>
    </body>
    </html>
    """
    
    chapter3_content = """
    <html>
    <head>
        <title>Chapter 3</title>
    </head>
    <body>
        <h1>Chapter 3: Getting Started</h1>
        <p>Now that you understand the principles behind RSVP reading, let's explore how to get started with this application.</p>
        <p>Begin by selecting a comfortable reading speed. Most beginners find success starting at around 200 to 250 words per minute, which is close to their natural reading pace.</p>
        <p>As you become more comfortable with the format, you can gradually increase the speed. Pay attention to your comprehension level – there's no benefit to reading quickly if you're not understanding the content.</p>
        <p>Use the pause and resume functions liberally. If you encounter a complex concept or need time to process information, don't hesitate to pause and reflect.</p>
        <p>Practice regularly with different types of content. Start with familiar topics and gradually move to more challenging material as your skills improve.</p>
        <p>Remember, RSVP reading is a skill that improves with practice. Don't be discouraged if it feels awkward at first – most readers find their rhythm within a few sessions.</p>
    </body>
    </html>
    """
    
    # Create chapters
    c1 = epub.EpubHtml(title='Introduction to RSVP Reading', file_name='chap_01.xhtml', lang='en')
    c1.content = chapter1_content
    
    c2 = epub.EpubHtml(title='Benefits of Speed Reading', file_name='chap_02.xhtml', lang='en')
    c2.content = chapter2_content
    
    c3 = epub.EpubHtml(title='Getting Started', file_name='chap_03.xhtml', lang='en')
    c3.content = chapter3_content
    
    # Add chapters to book
    book.add_item(c1)
    book.add_item(c2)
    book.add_item(c3)
    
    # Create table of contents
    book.toc = (
        epub.Link("chap_01.xhtml", "Introduction to RSVP Reading", "intro"),
        epub.Link("chap_02.xhtml", "Benefits of Speed Reading", "benefits"),
        epub.Link("chap_03.xhtml", "Getting Started", "getting_started")
    )
    
    # Add default NCX and Nav files
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())
    
    # Create spine
    book.spine = ['nav', c1, c2, c3]
    
    # Create the EPUB file
    epub_path = 'test_book.epub'
    epub.write_epub(epub_path, book)
    
    print(f"Test EPUB created: {epub_path}")
    return epub_path

if __name__ == "__main__":
    create_test_epub()