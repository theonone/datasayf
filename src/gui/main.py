import sys
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QStackedWidget, QFileDialog, QMessageBox,
    QDialog, QWidget,
)

from .backend import Backend
from .dialogs import CreateVaultDialog, UnlockDialog
from .pages import LibraryPage, ContentPage, TrashPage

import vaults.vman as v


def show_error(parent: QWidget, error: Exception):
    QMessageBox.critical(parent, "Operation failed", str(error))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Datasayf")
        self.resize(1100, 720)
        self.setMinimumSize(800, 550)
        self.current_vault: dict | None = None

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        self.library_page = LibraryPage()
        self.content_page = ContentPage()
        self.trash_page = TrashPage()
        for page in (self.library_page, self.content_page, self.trash_page):
            self.stack.addWidget(page)

        self.library_page.create_requested.connect(self.create_vault)
        self.library_page.open_requested.connect(self.open_vault)
        self.library_page.root_requested.connect(self.change_root)
        self.library_page.browse_requested.connect(self.browse_root)
        self.library_page.zip_requested.connect(self.zip_vault)

        self.content_page.add_requested.connect(self.add_files)
        self.content_page.export_requested.connect(self.export_file)
        self.content_page.delete_requested.connect(self.delete_file)
        self.content_page.trash_requested.connect(self.open_trash)
        self.content_page.lock_requested.connect(self.lock_vault)

        self.trash_page.back_requested.connect(lambda: self.stack.setCurrentWidget(self.content_page))
        self.trash_page.lock_requested.connect(self.lock_vault)
        self.trash_page.restore_requested.connect(self.restore_file)
        self.trash_page.purge_requested.connect(self.purge_file)

        self.library_page.set_root(str(Backend.get_vaults_root()))
        self.reload_vaults()

    def reload_vaults(self):
        try:
            self.library_page.set_root(str(Backend.get_vaults_root()))
            self.library_page.set_vaults(Backend.get_vaults())
        except Exception as error:
            show_error(self, error)

    def browse_root(self):
        path = QFileDialog.getExistingDirectory(self, "Choose vault directory",
                                                self.library_page.root_input.text())
        if path:
            self.library_page.root_input.setText(path)
            self.change_root(path)

    def change_root(self, path: str):
        if not path:
            return
        try:
            Backend.set_vaults_root(path)
            self.reload_vaults()
        except Exception as error:
            show_error(self, error)

    def zip_vault(self, vault: dict):
        dest = QFileDialog.getExistingDirectory(self, "Choose zip destination",
                                                        self.library_page.root_input.text())
        v.zip_vault(vault["name"], dest)
        
        

    def create_vault(self):
        dialog = CreateVaultDialog(self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            Backend.create_vault(**dialog.get_data())
            self.reload_vaults()
            QMessageBox.information(self, "Success", "Vault created successfully.")
        except Exception as error:
            show_error(self, error)

    def open_vault(self, vault: dict):
        dialog = UnlockDialog(vault, self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        password = dialog.get_password()
        try:
            Backend.unlock(vault, password)
            self.current_vault = vault
            self.content_page.set_vault(vault)
            self.reload_files()
            self.stack.setCurrentWidget(self.content_page)
        except Exception as error:
            Backend.lock()
            show_error(self, error)
        finally:
            password = None

    def lock_vault(self):
        Backend.lock()
        self.current_vault = None
        self.content_page.set_files([])
        self.content_page.search_input.clear()
        self.trash_page.set_entries([])
        self.stack.setCurrentWidget(self.library_page)

    def reload_files(self):
        if Backend.is_open():
            self.content_page.set_files(Backend.files())

    def add_files(self):
        paths, _ = QFileDialog.getOpenFileNames(self, "Add files to vault")
        if not paths:
            return
        try:
            for path in paths:
                Backend.add_file(path)
            self.reload_files()
        except Exception as error:
            show_error(self, error)

    def export_file(self, name: str):
        destination, _ = QFileDialog.getSaveFileName(self, "Export file", name)
        if not destination:
            return
        try:
            Backend.export_file(name, destination)
            QMessageBox.information(self, "Export complete", "File exported successfully.")
        except Exception as error:
            show_error(self, error)

    def delete_file(self, name: str):
        answer = QMessageBox.question(
            self, "Move to trash", f"Move '{name}' to the vault trash?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            Backend.delete_file(name)
            self.reload_files()
        except Exception as error:
            show_error(self, error)

    def open_trash(self):
        try:
            self.trash_page.set_entries(Backend.trash())
            self.stack.setCurrentWidget(self.trash_page)
        except Exception as error:
            show_error(self, error)

    def restore_file(self, trash_id: str):
        try:
            Backend.restore(trash_id)
            self.trash_page.set_entries(Backend.trash())
            self.reload_files()
        except Exception as error:
            show_error(self, error)

    def purge_file(self, trash_id: str):
        answer = QMessageBox.question(
            self, "Delete permanently",
            "This file will be permanently deleted and cannot be recovered. Continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            Backend.purge(trash_id)
            self.trash_page.set_entries(Backend.trash())
        except Exception as error:
            show_error(self, error)


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    stylesheet = Path("gui/styles.css")
    if stylesheet.is_file():
        app.setStyleSheet(stylesheet.read_text(encoding="utf-8"))

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
