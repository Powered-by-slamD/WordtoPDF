import os
import time
from typing import List, Callable
from pypdf import PdfWriter, PdfReader
import win32com.client

class WordToPDFConverter:
    def __init__(self):
        self.word_app = None

    def initialize_word(self):
        """Initialize the Word application in the background."""
        if self.word_app is None:
            # DispatchEx creates a new isolated instance
            self.word_app = win32com.client.DispatchEx("Word.Application")
            self.word_app.Visible = False
            self.word_app.DisplayAlerts = False

    def quit_word(self):
        """Quit the Word application."""
        if self.word_app is not None:
            try:
                self.word_app.Quit()
            except Exception as e:
                print(f"Error quitting Word: {e}")
            self.word_app = None

    def convert_to_pdf(self, word_path: str, pdf_path: str) -> bool:
        """Convert a single Word document to PDF."""
        try:
            word_path = os.path.abspath(word_path)
            pdf_path = os.path.abspath(pdf_path)
            
            self.initialize_word()
            doc = self.word_app.Documents.Open(word_path, ReadOnly=True)
            # wdFormatPDF = 17
            doc.SaveAs(pdf_path, FileFormat=17)
            doc.Close()
            return True
        except Exception as e:
            print(f"Error converting {word_path} to PDF: {e}")
            return False

    def merge_pdfs(self, pdf_paths: List[str], output_path: str, progress_callback: Callable[[int, int], None] = None, titles: List[str] = None) -> bool:
        """Merge multiple PDFs into a single file and add bookmarks."""
        try:
            writer = PdfWriter()
            
            total_pdfs = len(pdf_paths)

            for i, pdf_path in enumerate(pdf_paths):
                if progress_callback:
                    progress_callback(i + 1, total_pdfs)
                
                reader = PdfReader(pdf_path)
                
                # Add bookmark (Table of Contents entry)
                if titles and i < len(titles):
                    title = titles[i]
                else:
                    title = os.path.splitext(os.path.basename(pdf_path))[0]
                current_page_index = len(writer.pages)
                
                for page in reader.pages:
                    writer.add_page(page)
                
                # Level 1 bookmark pointing to the start page of this document
                writer.add_outline_item(title, current_page_index)

            with open(output_path, "wb") as f:
                writer.write(f)
            return True
        except Exception as e:
            print(f"Error merging PDFs: {e}")
            return False
