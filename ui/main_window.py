import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QAbstractItemView, QHeaderView,
    QFileDialog, QProgressBar, QLabel, QRadioButton, QButtonGroup,
    QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal

class FileListTable(QTableWidget):
    """Custom QTableWidget with Drag and Drop support for files."""
    filesDropped = pyqtSignal(list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setColumnCount(2)
        self.setHorizontalHeaderLabels(["File Name", "Location"])
        self.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.setSortingEnabled(True)
        
        # Setup Internal Drag and Drop for reordering
        self.setDragEnabled(True)
        self.setAcceptDrops(True)
        self.viewport().setAcceptDrops(True)
        self.setDragDropOverwriteMode(False)
        self.setDropIndicatorShown(True)
        
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            super().dragMoveEvent(event)

    def dropEvent(self, event):
        if event.mimeData().hasUrls():
            event.setDropAction(Qt.DropAction.CopyAction)
            event.accept()
            links = []
            for url in event.mimeData().urls():
                if url.isLocalFile():
                    path = url.toLocalFile()
                    if path.lower().endswith(('.doc', '.docx')):
                        links.append(path)
            if links:
                self.filesDropped.emit(links)
        else:
            # Handle internal move manually to avoid blank rows
            if event.source() == self:
                rows = set([item.row() for item in self.selectedItems()])
                if not rows:
                    return
                
                target_row = self.rowAt(event.position().toPoint().y())
                if target_row == -1:
                    target_row = self.rowCount()
                
                # Turn off sorting temporarily while reordering to preserve manual order
                self.setSortingEnabled(False)
                
                # Extract data of selected rows
                extracted_data = []
                for r in sorted(rows):
                    name_item = self.item(r, 0)
                    loc_item = self.item(r, 1)
                    if name_item and loc_item:
                        extracted_data.append((name_item.text(), loc_item.text()))
                
                # Remove selected rows from bottom to top
                for r in sorted(rows, reverse=True):
                    self.removeRow(r)
                
                # Adjust target row if we removed rows above it
                rows_above = sum(1 for r in rows if r < target_row)
                target_row -= rows_above
                
                # Insert data at target row
                for i, (name, loc) in enumerate(extracted_data):
                    self.insertRow(target_row + i)
                    name_item = QTableWidgetItem(name)
                    name_item.setFlags(name_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                    loc_item = QTableWidgetItem(loc)
                    loc_item.setFlags(loc_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                    self.setItem(target_row + i, 0, name_item)
                    self.setItem(target_row + i, 1, loc_item)
                
                # Select the newly moved rows
                self.clearSelection()
                for i in range(len(extracted_data)):
                    self.selectRow(target_row + i)
                
                # Tell Qt we handled it, but set action to Ignore so it doesn't auto-delete the source items
                event.setDropAction(Qt.DropAction.IgnoreAction)
                event.accept()

    def add_files(self, file_paths):
        # Disable sorting while adding to avoid inserting in the middle of our iteration
        sorting_enabled = self.isSortingEnabled()
        self.setSortingEnabled(False)
        
        existing_files = set(self.get_all_files())
        
        for path in file_paths:
            path = os.path.normpath(path)
            if path not in existing_files:
                current_rows = self.rowCount()
                self.insertRow(current_rows)
                
                name = os.path.basename(path)
                loc = os.path.dirname(path)
                
                name_item = QTableWidgetItem(name)
                name_item.setFlags(name_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                
                loc_item = QTableWidgetItem(loc)
                loc_item.setFlags(loc_item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                
                self.setItem(current_rows, 0, name_item)
                self.setItem(current_rows, 1, loc_item)
                existing_files.add(path)
        
        if sorting_enabled:
            self.setSortingEnabled(True)

    def get_all_files(self):
        files = []
        for row in range(self.rowCount()):
            name_item = self.item(row, 0)
            loc_item = self.item(row, 1)
            if name_item and loc_item:
                files.append(os.path.join(loc_item.text(), name_item.text()))
        return files

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Portable Word to PDF Converter")
        self.setMinimumSize(800, 500)
        
        # Main widget and layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)

        # File List
        self.file_list = FileListTable()
        self.file_list.filesDropped.connect(self.file_list.add_files)
        self.layout.addWidget(QLabel("Drag and drop Word files below, or use the buttons. Drag rows to reorder."))
        self.layout.addWidget(self.file_list)

        # Buttons Layout
        self.btn_layout = QHBoxLayout()
        
        self.btn_add_files = QPushButton("Add Files")
        self.btn_add_folder = QPushButton("Add Folder")
        self.btn_remove = QPushButton("Remove Selected")
        self.btn_clear = QPushButton("Clear List")
        
        self.btn_layout.addWidget(self.btn_add_files)
        self.btn_layout.addWidget(self.btn_add_folder)
        self.btn_layout.addWidget(self.btn_remove)
        self.btn_layout.addWidget(self.btn_clear)
        self.layout.addLayout(self.btn_layout)

        # Options Layout
        self.options_layout = QHBoxLayout()
        self.radio_individual = QRadioButton("Convert to Individual PDFs")
        self.radio_merged = QRadioButton("Merge into Single PDF")
        self.radio_individual.setChecked(True)
        
        self.btn_group = QButtonGroup()
        self.btn_group.addButton(self.radio_individual)
        self.btn_group.addButton(self.radio_merged)
        
        self.options_layout.addWidget(self.radio_individual)
        self.options_layout.addWidget(self.radio_merged)
        self.options_layout.addStretch()
        self.layout.addLayout(self.options_layout)

        # Progress and Action Layout
        self.action_layout = QHBoxLayout()
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        
        self.btn_convert = QPushButton("Convert")
        self.btn_convert.setMinimumWidth(150)
        self.btn_convert.setStyleSheet("font-weight: bold; padding: 10px;")
        
        self.action_layout.addWidget(self.progress_bar)
        self.action_layout.addWidget(self.btn_convert)
        self.layout.addLayout(self.action_layout)

        # Connect signals
        self.btn_add_files.clicked.connect(self.on_add_files)
        self.btn_add_folder.clicked.connect(self.on_add_folder)
        self.btn_remove.clicked.connect(self.on_remove_selected)
        self.btn_clear.clicked.connect(self.on_clear_list)

    def on_add_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Select Word Documents", "", "Word Documents (*.doc *.docx)"
        )
        if files:
            self.file_list.add_files(files)

    def on_add_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Folder")
        if folder:
            files = []
            for root, _, filenames in os.walk(folder):
                for filename in filenames:
                    if filename.lower().endswith(('.doc', '.docx')):
                        files.append(os.path.join(root, filename))
            if files:
                self.file_list.add_files(files)

    def on_remove_selected(self):
        rows = set(item.row() for item in self.file_list.selectedItems())
        for row in sorted(rows, reverse=True):
            self.file_list.removeRow(row)

    def on_clear_list(self):
        self.file_list.setRowCount(0)

    def get_selected_mode(self):
        if self.radio_merged.isChecked():
            return "merged"
        return "individual"
