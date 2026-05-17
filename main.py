import sys
import os
import tempfile
import importlib.util
from PyQt6.QtWidgets import QApplication, QMessageBox, QFileDialog
from PyQt6.QtCore import QThread, QObject, pyqtSignal

# Ensure absolute import path for utils
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from ui.main_window import MainWindow
from utils.config import SettingsHandler
from core.converter import WordToPDFConverter

class ConverterWorker(QObject):
    finished = pyqtSignal(bool, str)
    progress = pyqtSignal(int, int, str)
    
    def __init__(self, files, mode, output_path=None):
        super().__init__()
        self.files = files
        self.mode = mode
        self.output_path = output_path

    def run(self):
        try:
            converter = WordToPDFConverter()
            
            total_files = len(self.files)
            if total_files == 0:
                self.finished.emit(True, "No files to convert.")
                return

            if self.mode == "individual":
                for i, word_path in enumerate(self.files):
                    self.progress.emit(i, total_files, f"Converting: {os.path.basename(word_path)}")
                    # PDF output alongside the original file
                    pdf_path = os.path.splitext(word_path)[0] + ".pdf"
                    success = converter.convert_to_pdf(word_path, pdf_path)
                    if not success:
                        converter.quit_word()
                        self.finished.emit(False, f"Failed to convert: {word_path}")
                        return
                
                converter.quit_word()
                self.progress.emit(total_files, total_files, "Done!")
                self.finished.emit(True, "All files converted successfully.")

            elif self.mode == "merged":
                if not self.output_path:
                    self.finished.emit(False, "No output path specified for merged PDF.")
                    return
                
                temp_dir = tempfile.mkdtemp()
                temp_pdfs = []
                titles = []
                
                for i, word_path in enumerate(self.files):
                    self.progress.emit(i, total_files, f"Converting to temp: {os.path.basename(word_path)}")
                    temp_pdf_path = os.path.join(temp_dir, f"temp_{i}.pdf")
                    success = converter.convert_to_pdf(word_path, temp_pdf_path)
                    if not success:
                        converter.quit_word()
                        self.finished.emit(False, f"Failed to convert: {word_path}")
                        return
                    temp_pdfs.append(temp_pdf_path)
                    titles.append(os.path.splitext(os.path.basename(word_path))[0])
                
                converter.quit_word()
                
                self.progress.emit(total_files, total_files, "Merging PDFs...")
                success = converter.merge_pdfs(temp_pdfs, self.output_path, titles=titles)
                
                # Cleanup temp files
                for tmp_pdf in temp_pdfs:
                    try:
                        os.remove(tmp_pdf)
                    except:
                        pass
                try:
                    os.rmdir(temp_dir)
                except:
                    pass

                if success:
                    self.finished.emit(True, "Successfully created merged PDF.")
                else:
                    self.finished.emit(False, "Failed to merge PDFs.")

        except Exception as e:
            self.finished.emit(False, str(e))

class AppController:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.settings = SettingsHandler()
        self.window = MainWindow()
        
        # Load settings
        last_dir = self.settings.get("last_directory", "")
        
        # Connect main window signals
        self.window.btn_convert.clicked.connect(self.start_conversion)
        
        self.worker = None
        self.thread = None

    def start_conversion(self):
        files = self.window.file_list.get_all_files()
        if not files:
            QMessageBox.warning(self.window, "Warning", "Please add files to convert.")
            return

        mode = self.window.get_selected_mode()
        output_path = None
        
        if mode == "merged":
            output_path, _ = QFileDialog.getSaveFileName(
                self.window, "Save Merged PDF As", "Merged_Document.pdf", "PDF Files (*.pdf)"
            )
            if not output_path:
                return # User cancelled
            
            # Save the directory to settings
            self.settings.set("last_directory", os.path.dirname(output_path))

        self.window.btn_convert.setEnabled(False)
        self.window.progress_bar.setValue(0)
        self.window.progress_bar.setMaximum(len(files))

        self.thread = QThread()
        self.worker = ConverterWorker(files, mode, output_path)
        self.worker.moveToThread(self.thread)
        
        self.thread.started.connect(self.worker.run)
        self.worker.finished.connect(self.on_conversion_finished)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        self.worker.progress.connect(self.update_progress)
        
        self.thread.start()

    def update_progress(self, value, total, message):
        self.window.progress_bar.setMaximum(total)
        self.window.progress_bar.setValue(value)
        self.window.progress_bar.setFormat(f"%v/%m - {message}")

    def on_conversion_finished(self, success, message):
        self.window.btn_convert.setEnabled(True)
        if success:
            QMessageBox.information(self.window, "Success", message)
        else:
            QMessageBox.critical(self.window, "Error", f"Conversion failed:\n{message}")

    def run(self):
        self.window.show()
        sys.exit(self.app.exec())

if __name__ == "__main__":
    controller = AppController()
    controller.run()
