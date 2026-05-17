# Portable Word-to-PDF Converter

A high-performance, standalone Windows desktop application designed to convert Microsoft Word documents (`.doc`, `.docx`) into PDF files. It features a drag-and-drop graphical interface, batch processing, and the ability to merge multiple Word documents into a single, bookmarked PDF.

## Features

- **Batch Conversion**: Convert multiple Word documents to individual PDFs in a single click.
- **PDF Merging with Bookmarks**: Combine multiple Word documents into a single PDF. The application automatically generates a Table of Contents (bookmarks) based on the original filenames.
- **Drag-and-Drop UI**: Seamlessly drag files from Windows Explorer into the application. Reorder the conversion sequence by dragging rows within the app.
- **Standalone Executable**: Works entirely offline with zero installation required. Just run the `.exe`.
- **Background Processing**: Uses hidden instances of Microsoft Word to perform conversions without disrupting your workflow.

## Requirements

- **Microsoft Word** must be installed on the host Windows machine (the app utilizes Word's native COM interface for 100% accurate formatting).
- **Windows OS** (Tested on Windows 10/11).

## Tech Stack

- **Python 3.14+**
- **PyQt6** for the graphical user interface.
- **pypdf** for merging PDFs and generating bookmarks.
- **pywin32** for interacting with Microsoft Word's COM interface.
- **PyInstaller** for packaging the application into a standalone executable.

## Usage

1. Open `WordToPDF.exe`.
2. Drag and drop `.doc` or `.docx` files into the main window, or use the "Add Files" / "Add Folder" buttons.
3. Manually reorder the files by dragging the rows up or down if a specific sequence is needed.
4. Choose the conversion mode:
   - **Convert to Individual PDFs**: Each Word document will be converted to a PDF in its original folder.
   - **Merge into Single PDF**: All listed documents will be merged into one continuous PDF file, and you will be prompted to choose a save location.
5. Click **Convert** and wait for the progress bar to complete.

## License

This project is open-source and available under the [GNU General Public License v3.0](LICENSE).
