
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import vaults.vman as vman
import vaults.controller as c
import meta

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QFileDialog,
    QMessageBox,
    QStackedWidget,
    QFrame,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QInputDialog,
)


class Backend:
    ctrl: c.VaultController | None = None

    @staticmethod
    def get_vaults() -> list[dict]:
        return vman.ls_vaults()

    @staticmethod
    def create_vault(
        name: str,
        owner: str,
        password: str,
    ) -> None:
        vman.create_vault(name, owner, password)

    @staticmethod
    def unlock_vault(vault: dict, password: str) -> Any:
        Backend.ctrl = c.VaultController(meta.VAULTS_ROOT / vault["name"], password)
        Backend.ctrl.initialize()

    @staticmethod
    def lock_vault() -> None:
        Backend.ctrl = None

    @staticmethod
    def get_files() -> list[dict]:
        return Backend.ctrl.ls()

    @staticmethod
    def add_file(source_path: str) -> None:
        Backend.ctrl.add(Path(source_path))

    @staticmethod
    def export_file(
        name: str,
        destination: str,
    ) -> None:
        Backend.ctrl.read(name, Path(destination))

    @staticmethod
    def delete_file(name: str) -> None:
        Backend.ctrl.delete(name)


    @staticmethod
    def any_open() -> bool:
        return not (Backend.ctrl is None)



STYLESHEET = """
QWidget {
    background-color: #20252d;
    color: #e6e9ef;
    font-family: "Inter", "Segoe UI", sans-serif;
    font-size: 13px;
}

QMainWindow {
    background-color: #20252d;
}

QLabel#title {
    font-size: 27px;
    font-weight: 650;
    color: #ffffff;
}

QLabel#subtitle {
    color: #aab3c0;
    font-size: 13px;
}

QLabel#section {
    color: #dce2eb;
    font-size: 15px;
    font-weight: 600;
}

QFrame#card {
    background-color: #2b323d;
    border: 1px solid #394351;
    border-radius: 12px;
}

QFrame#sidebar {
    background-color: #1a1f26;
    border-right: 1px solid #343b47;
}

QPushButton {
    background-color: #343d49;
    color: #e6e9ef;
    border: none;
    border-radius: 8px;
    padding: 9px 15px;
}

QPushButton:hover {
    background-color: #414c5b;
}

QPushButton:pressed {
    background-color: #303945;
}

QPushButton#primary {
    background-color: #416faF;
    color: white;
    font-weight: 600;
}

QPushButton#primary:hover {
    background-color: #5182c4;
}

QPushButton#danger {
    background-color: #743d43;
    color: white;
}

QPushButton#danger:hover {
    background-color: #914a52;
}

QPushButton#flat {
    background-color: transparent;
    text-align: left;
    padding: 10px;
}

QPushButton#flat:hover {
    background-color: #303945;
}

QLineEdit {
    background-color: #2b323d;
    border: 1px solid #414b59;
    border-radius: 8px;
    padding: 10px;
    selection-background-color: #416faf;
}

QLineEdit:focus {
    border: 1px solid #6698d5;
}

QTableWidget {
    background-color: #252c35;
    alternate-background-color: #2b323d;
    border: 1px solid #394351;
    border-radius: 10px;
    gridline-color: #394351;
    selection-background-color: #3b5574;
    selection-color: white;
}

QHeaderView::section {
    background-color: #2b323d;
    color: #aeb8c6;
    border: none;
    border-bottom: 1px solid #414b59;
    padding: 10px;
    font-weight: 600;
}

QScrollBar:vertical {
    background: #20252d;
    width: 8px;
}

QScrollBar::handle:vertical {
    background: #495463;
    border-radius: 4px;
    min-height: 25px;
}

QDialog {
    background-color: #20252d;
}

QMessageBox {
    background-color: #20252d;
}
"""



def make_label(
    text: str,
    object_name: str | None = None,
) -> QLabel:
    label = QLabel(text)

    if object_name:
        label.setObjectName(object_name)

    return label


def make_button(
    text: str,
    primary: bool = False,
) -> QPushButton:
    button = QPushButton(text)

    if primary:
        button.setObjectName("primary")

    return button


def show_error(parent: QWidget, error: Exception) -> None:
    QMessageBox.critical(
        parent,
        "Operation failed",
        str(error),
    )



class CreateVaultDialog(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Create vault")
        self.setMinimumWidth(400)

        layout = QVBoxLayout(self)
        layout.setSpacing(18)

        layout.addWidget(make_label("Create a new vault", "title"))
        layout.addWidget(
            make_label(
                "Choose a name, owner, location and password.",
                "subtitle",
            )
        )

        form = QFormLayout()
        form.setSpacing(12)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("My Vault")

        self.owner_input = QLineEdit()
        self.owner_input.setPlaceholderText("Your name")


        browse_button = make_button("Browse")
        browse_button.clicked.connect(self.browse_location)


        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Password")

        self.confirm_input = QLineEdit()
        self.confirm_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_input.setPlaceholderText("Confirm password")

        form.addRow("Name", self.name_input)
        form.addRow("Owner", self.owner_input)
        form.addRow("Password", self.password_input)
        form.addRow("Confirm", self.confirm_input)

        layout.addLayout(form)

        buttons = QHBoxLayout()
        buttons.addStretch()

        cancel = make_button("Cancel")
        create = make_button("Create vault", primary=True)

        cancel.clicked.connect(self.reject)
        create.clicked.connect(self.validate)

        buttons.addWidget(cancel)
        buttons.addWidget(create)

        layout.addLayout(buttons)

    def browse_location(self):
        path = QFileDialog.getExistingDirectory(
            self,
            "Choose vault location",
        )

        if path:
            self.location_input.setText(path)

    def validate(self):
        name = self.name_input.text().strip()
        owner = self.owner_input.text().strip()
        password = self.password_input.text()

        if not all([name, owner, password]):
            QMessageBox.warning(
                self,
                "Missing information",
                "Please fill in all fields.",
            )
            return

        if password != self.confirm_input.text():
            QMessageBox.warning(
                self,
                "Password mismatch",
                "The passwords do not match.",
            )
            return

        self.accept()

    def get_data(self) -> dict:
        return {
            "name": self.name_input.text().strip(),
            "owner": self.owner_input.text().strip(),
            "password": self.password_input.text(),
        }



class UnlockDialog(QDialog):

    def __init__(self, vault: dict, parent=None):
        super().__init__(parent)

        self.vault = vault

        self.setWindowTitle("Unlock vault")
        self.setMinimumWidth(380)

        layout = QVBoxLayout(self)
        layout.setSpacing(16)

        layout.addWidget(
            make_label(vault.get("name", "Vault"), "title")
        )

        layout.addWidget(
            make_label(
                f"Owned by {vault.get('owner', 'Unknown')}",
                "subtitle",
            )
        )

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Enter vault password")
        self.password_input.returnPressed.connect(self.accept)

        layout.addWidget(self.password_input)

        buttons = QHBoxLayout()
        buttons.addStretch()

        cancel = make_button("Cancel")
        unlock = make_button("Unlock", primary=True)

        cancel.clicked.connect(self.reject)
        unlock.clicked.connect(self.accept)

        buttons.addWidget(cancel)
        buttons.addWidget(unlock)

        layout.addLayout(buttons)

    def get_password(self) -> str:
        return self.password_input.text()



class VaultCard(QFrame):

    clicked = Signal()

    def __init__(self, vault: dict, parent=None):
        super().__init__(parent)

        self.setObjectName("card")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)

        icon = make_label("🔐")

        info = QVBoxLayout()
        info.addWidget(
            make_label(vault.get("name", "Unnamed vault"), "section")
        )
        info.addWidget(
            make_label(
                f"Owner: {vault.get('owner', 'Unknown')}",
                "subtitle",
            )
        )

        layout.addWidget(icon)
        layout.addLayout(info)
        layout.addStretch()

        open_button = make_button("Open")
        open_button.clicked.connect(self.clicked.emit)

        layout.addWidget(open_button)

        self.setCursor(Qt.CursorShape.PointingHandCursor)



class VaultLibraryPage(QWidget):

    open_requested = Signal(dict)
    create_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(36, 32, 36, 32)
        self.layout.setSpacing(20)

        header = QHBoxLayout()

        titles = QVBoxLayout()
        titles.addWidget(make_label("Your vaults", "title"))
        titles.addWidget(
            make_label(
                "Secure storage for your files and secrets.",
                "subtitle",
            )
        )

        create_button = make_button("+ Create vault", primary=True)
        create_button.clicked.connect(self.create_requested.emit)

        header.addLayout(titles)
        header.addStretch()
        header.addWidget(create_button)

        self.layout.addLayout(header)

        self.vault_container = QVBoxLayout()
        self.vault_container.setSpacing(12)

        self.layout.addLayout(self.vault_container)
        self.layout.addStretch()

    def set_vaults(self, vaults: list[dict]):
        while self.vault_container.count():
            item = self.vault_container.takeAt(0)

            if item.widget():
                item.widget().deleteLater()

        if not vaults:
            empty = QFrame()
            empty.setObjectName("card")

            empty_layout = QVBoxLayout(empty)
            empty_layout.setContentsMargins(25, 35, 25, 35)
            empty_layout.setSpacing(12)

            empty_layout.addWidget(
                make_label("No vaults yet", "section"),
                alignment=Qt.AlignmentFlag.AlignCenter,
            )
            empty_layout.addWidget(
                make_label(
                    "Create your first vault to get started.",
                    "subtitle",
                ),
                alignment=Qt.AlignmentFlag.AlignCenter,
            )

            self.vault_container.addWidget(empty)
            return

        for vault in vaults:
            card = VaultCard(vault)
            card.clicked.connect(
                lambda v=vault: self.open_requested.emit(v)
            )
            self.vault_container.addWidget(card)



class VaultContentPage(QWidget):

    add_requested = Signal()
    export_requested = Signal(str)
    delete_requested = Signal(str)
    lock_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(36, 32, 36, 32)
        layout.setSpacing(18)

        # Header

        header = QHBoxLayout()

        self.title = make_label("Vault", "title")
        self.subtitle = make_label("", "subtitle")

        titles = QVBoxLayout()
        titles.addWidget(self.title)
        titles.addWidget(self.subtitle)

        lock_button = make_button("Lock vault")
        lock_button.clicked.connect(self.lock_requested.emit)

        header.addLayout(titles)
        header.addStretch()
        header.addWidget(lock_button)

        layout.addLayout(header)

        # Toolbar

        toolbar = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search files...")
        self.search_input.textChanged.connect(self.filter_files)

        add_button = make_button("+ Add files", primary=True)
        add_button.clicked.connect(self.add_requested.emit)

        toolbar.addWidget(self.search_input)
        toolbar.addWidget(add_button)

        layout.addLayout(toolbar)

        # File table

        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels([
            "Name",
            "Size",
            "Modified",
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )
        self.table.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        self.table.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents
        )

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        self.table.setAlternatingRowColors(True)

        self.table.doubleClicked.connect(self.export_selected)

        layout.addWidget(self.table)

        # Bottom actions

        actions = QHBoxLayout()

        export_button = make_button("Export")
        delete_button = make_button("Delete")

        export_button.clicked.connect(self.export_selected)
        delete_button.clicked.connect(self.delete_selected)

        actions.addWidget(export_button)
        actions.addWidget(delete_button)
        actions.addStretch()

        layout.addLayout(actions)

        self.files: list[dict] = []

    def set_vault(self, vault: dict):
        self.title.setText(vault.get("name", "Vault"))
        self.subtitle.setText(
            f"Owned by {vault.get('owner', 'Unknown')}"
        )

    def set_files(self, files: list[dict]):
        self.files = files
        self.filter_files()

    def filter_files(self):
        query = self.search_input.text().lower()

        filtered = [
            file for file in self.files
            if query in file.get("name", "").lower()
        ]

        self.table.setRowCount(len(filtered))

        for row, file in enumerate(filtered):
            name_item = QTableWidgetItem(file.get("name", "Unnamed"))
            size_item = QTableWidgetItem(
                self.format_size(file.get("size", 0))
            )
            modified_item = QTableWidgetItem(
                file.get("modified", "Unknown")
            )

            # Keep the backend file ID attached to the name item.
            name_item.setData(
                Qt.ItemDataRole.UserRole,
                file.get("id"),
            )

            self.table.setItem(row, 0, name_item)
            self.table.setItem(row, 1, size_item)
            self.table.setItem(row, 2, modified_item)

        self.table.setColumnHidden(0, False)

    @staticmethod
    def format_size(size: int) -> str:
        units = ["B", "KB", "MB", "GB"]
        value = float(size)

        for unit in units:
            if value < 1024 or unit == "GB":
                return f"{value:.1f} {unit}"
            value /= 1024

        return f"{value:.1f} GB"

    def selected_file_name(self) -> str | None:
        row = self.table.currentRow()

        if row < 0:
            return None

        item = self.table.item(row, 0)

        if item is None:
            return None

        return item.text()

    def export_selected(self):
        fname = self.selected_file_name()

        if fname is not None:
            self.export_requested.emit(fname)

    def delete_selected(self):
        fname = self.selected_file_name()

        if fname is not None:
            self.delete_requested.emit(fname)



class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Datasayf")
        self.resize(1100, 720)
        self.setMinimumSize(800, 550)

        self.current_vault: dict | None = None

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.library_page = VaultLibraryPage()
        self.content_page = VaultContentPage()

        self.stack.addWidget(self.library_page)
        self.stack.addWidget(self.content_page)

        self.library_page.create_requested.connect(
            self.create_vault
        )
        self.library_page.open_requested.connect(
            self.open_vault
        )

        self.content_page.add_requested.connect(
            self.add_files
        )
        self.content_page.export_requested.connect(
            self.export_file
        )
        self.content_page.delete_requested.connect(
            self.delete_file
        )
        self.content_page.lock_requested.connect(
            self.lock_vault
        )

        self.reload_vaults()

    # --------------------------------------------------------
    # Vault library
    # --------------------------------------------------------

    def reload_vaults(self):
        try:
            vaults = Backend.get_vaults()
            self.library_page.set_vaults(vaults)

        except Exception as error:
            show_error(self, error)

    def create_vault(self):
        dialog = CreateVaultDialog(self)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        data = dialog.get_data()

        try:
            Backend.create_vault(**data)
            QMessageBox.information(
                self,
                "Success",
                "Vault created successfully.",
            )
            self.reload_vaults()

        except Exception as error:
            show_error(self, error)


    def open_vault(self, vault: dict):
        dialog = UnlockDialog(vault, self)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        password = dialog.get_password()

        try:
            Backend.unlock_vault(vault, password)
            self.current_vault = vault

            self.content_page.set_vault(vault)
            self.reload_files()

            self.stack.setCurrentWidget(self.content_page)

        except Exception as error:
            show_error(self, error)

        finally:
            # Avoid retaining the password in this local variable.
            password = None

    def lock_vault(self):
        Backend.lock_vault()
        self.current_vault = None

        self.content_page.set_files([])
        self.content_page.search_input.clear()

        self.stack.setCurrentWidget(self.library_page)


    def reload_files(self):
        if not Backend.any_open():
            return

        try:
            files = Backend.get_files()
            self.content_page.set_files(files)

        except Exception as error:
            show_error(self, error)

    def add_files(self):
        if not Backend.any_open():
            return

        paths, _ = QFileDialog.getOpenFileNames(
            self,
            "Add files to vault",
        )

        if not paths:
            return

        try:
            for path in paths:
                Backend.add_file(path)

            self.reload_files()

        except Exception as error:
            show_error(self, error)

    def export_file(self, filename: str):
        if not Backend.any_open():
            return

        destination, _ = QFileDialog.getSaveFileName(
            self,
            "Export file",
            filename,
        )

        if not destination:
            return

        try:
            Backend.export_file(
                filename,
                destination,
            )

            QMessageBox.information(
                self,
                "Export complete",
                "File exported successfully.",
            )

        except Exception as error:
            show_error(self, error)

    def delete_file(self, fname: str):
        if not Backend.any_open():
            return

        answer = QMessageBox.question(
            self,
            "Delete file",
            "Are you sure you want to delete this file?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            Backend.delete_file(fname)
            self.reload_files()

        except Exception as error:
            show_error(self, error)



def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(STYLESHEET)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
