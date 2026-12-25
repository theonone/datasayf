from datetime import datetime
from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QFrame, QLabel, QPushButton, QLineEdit, QVBoxLayout, QHBoxLayout,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView, QFileDialog,
)

from .dialogs import button


def make_label(text: str, object_name: str | None = None) -> QLabel:
    widget = QLabel(text)
    if object_name:
        widget.setObjectName(object_name)
    return widget


def setup_table(table: QTableWidget):
    table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
    for column in range(1, table.columnCount()):
        table.horizontalHeader().setSectionResizeMode(column, QHeaderView.ResizeMode.ResizeToContents)
    table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    table.setAlternatingRowColors(True)


def format_size(size: int) -> str:
    value = float(size)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if value < 1024 or unit == "TB":
            return f"{value:.1f} {unit}"
        value /= 1024
    return f"{value:.1f} TB"


def format_time(value) -> str:
    try:
        return datetime.fromtimestamp(int(value)).strftime("%Y-%m-%d %H:%M")
    except (TypeError, ValueError, OSError):
        return "Unknown"


class VaultCard(QFrame):
    open_requested = Signal(dict)
    zip_requested = Signal(dict)

    def __init__(self, vault: dict, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 14)

        info = QVBoxLayout()
        info.addWidget(make_label(vault.get("name", "Unnamed vault"), "section"))
        info.addWidget(make_label(f"Owner: {vault.get('owner') or 'Unknown'}", "subtitle"))
        layout.addLayout(info)
        layout.addStretch()
        open_button = button("Open")
        zip_button = button("Zip")
        open_button.clicked.connect(lambda: self.open_requested.emit(vault))
        zip_button.clicked.connect(lambda: self.zip_requested.emit(vault))
        layout.addWidget(zip_button)
        layout.addWidget(open_button)
        


class LibraryPage(QWidget):
    open_requested = Signal(dict)
    zip_requested = Signal(dict)
    create_requested = Signal()
    root_requested = Signal(str)
    browse_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(36, 30, 36, 30)
        layout.setSpacing(18)

        header = QHBoxLayout()
        titles = QVBoxLayout()
        titles.addWidget(make_label("Your vaults", "title"))
        titles.addWidget(make_label("Secure storage for your files and secrets.", "subtitle"))
        header.addLayout(titles)
        header.addStretch()
        create = button("+ Create vault", True)
        create.clicked.connect(self.create_requested.emit)
        header.addWidget(create)
        layout.addLayout(header)

        # Vault root editor is intentionally prominent and sits above the list.
        root_row = QHBoxLayout()
        root_row.addWidget(make_label("Vault directory"))
        self.root_input = QLineEdit()
        self.root_input.setPlaceholderText("Path where Datasayf stores vaults")
        browse = button("Browse")
        apply = button("Apply")
        browse.clicked.connect(self.browse_requested.emit)
        apply.clicked.connect(lambda: self.root_requested.emit(self.root_input.text().strip()))
        root_row.addWidget(self.root_input, 1)
        root_row.addWidget(browse)
        root_row.addWidget(apply)
        layout.addLayout(root_row)

        self.vault_container = QVBoxLayout()
        self.vault_container.setSpacing(10)
        layout.addLayout(self.vault_container)
        layout.addStretch()

    def set_root(self, path: str):
        self.root_input.setText(path)

    def set_vaults(self, vaults: list[dict]):
        while self.vault_container.count():
            item = self.vault_container.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not vaults:
            empty = QFrame()
            empty.setObjectName("card")
            box = QVBoxLayout(empty)
            box.setContentsMargins(24, 30, 24, 30)
            box.addWidget(make_label("No vaults here", "section"), alignment=Qt.AlignmentFlag.AlignCenter)
            box.addWidget(make_label("Create a vault or choose another directory.", "subtitle"),
                          alignment=Qt.AlignmentFlag.AlignCenter)
            self.vault_container.addWidget(empty)
            return

        for vault in vaults:
            card = VaultCard(vault)
            card.open_requested.connect(self.open_requested.emit)
            card.zip_requested.connect(self.zip_requested.emit)
            self.vault_container.addWidget(card)


class ContentPage(QWidget):
    add_requested = Signal()
    export_requested = Signal(str)
    delete_requested = Signal(str)
    trash_requested = Signal()
    lock_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(36, 30, 36, 30)
        layout.setSpacing(16)

        header = QHBoxLayout()
        titles = QVBoxLayout()
        self.title = make_label("Vault", "title")
        self.subtitle = make_label("", "subtitle")
        titles.addWidget(self.title)
        titles.addWidget(self.subtitle)
        header.addLayout(titles)
        header.addStretch()
        trash = button("Trash")
        lock = button("Lock vault")
        trash.clicked.connect(self.trash_requested.emit)
        lock.clicked.connect(self.lock_requested.emit)
        header.addWidget(trash)
        header.addWidget(lock)
        layout.addLayout(header)

        toolbar = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search files...")
        self.search_input.textChanged.connect(self.filter_files)
        add = button("+ Add files", True)
        add.clicked.connect(self.add_requested.emit)
        toolbar.addWidget(self.search_input, 1)
        toolbar.addWidget(add)
        layout.addLayout(toolbar)

        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Name", "Size", "Added"])
        setup_table(self.table)
        self.table.doubleClicked.connect(self.export_selected)
        layout.addWidget(self.table)

        actions = QHBoxLayout()
        export = button("Export")
        delete = button("Move to trash")
        export.clicked.connect(self.export_selected)
        delete.clicked.connect(self.delete_selected)
        actions.addWidget(export)
        actions.addWidget(delete)
        actions.addStretch()
        layout.addLayout(actions)
        self.files: list[dict] = []

    def set_vault(self, vault: dict):
        self.title.setText(vault.get("name", "Vault"))
        self.subtitle.setText(f"Owned by {vault.get('owner') or 'Unknown'}")

    def set_files(self, files: list[dict]):
        self.files = files
        self.filter_files()

    def filter_files(self):
        query = self.search_input.text().casefold()
        filtered = [f for f in self.files if query in f.get("name", "").casefold()]
        self.table.setRowCount(len(filtered))
        for row, entry in enumerate(filtered):
            self.table.setItem(row, 0, QTableWidgetItem(entry.get("name", "Unnamed")))
            self.table.setItem(row, 1, QTableWidgetItem(format_size(entry.get("size", 0))))
            self.table.setItem(row, 2, QTableWidgetItem(format_time(entry.get("added"))))

    def selected_name(self) -> str | None:
        row = self.table.currentRow()
        item = self.table.item(row, 0) if row >= 0 else None
        return item.text() if item else None

    def export_selected(self):
        name = self.selected_name()
        if name:
            self.export_requested.emit(name)

    def delete_selected(self):
        name = self.selected_name()
        if name:
            self.delete_requested.emit(name)


class TrashPage(QWidget):
    back_requested = Signal()
    lock_requested = Signal()
    restore_requested = Signal(str)
    purge_requested = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(36, 30, 36, 30)
        layout.setSpacing(16)

        header = QHBoxLayout()
        titles = QVBoxLayout()
        titles.addWidget(make_label("Vault trash", "title"))
        titles.addWidget(make_label("Deleted files remain encrypted until permanently removed.", "subtitle"))
        header.addLayout(titles)
        header.addStretch()
        back = button("Back to files")
        lock = button("Lock vault")
        back.clicked.connect(self.back_requested.emit)
        lock.clicked.connect(self.lock_requested.emit)
        header.addWidget(back)
        header.addWidget(lock)
        layout.addLayout(header)

        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Name", "Deleted", "Size"])
        setup_table(self.table)
        layout.addWidget(self.table)

        actions = QHBoxLayout()
        restore = button("Restore")
        purge = button("Delete permanently")
        restore.clicked.connect(self.restore_selected)
        purge.clicked.connect(self.purge_selected)
        actions.addWidget(restore)
        actions.addWidget(purge)
        actions.addStretch()
        layout.addLayout(actions)
        self.entries: list[dict] = []

    def set_entries(self, entries: list[dict]):
        self.entries = entries
        self.table.setRowCount(len(entries))
        for row, entry in enumerate(entries):
            item = QTableWidgetItem(entry.get("name", "Unknown"))
            item.setData(Qt.ItemDataRole.UserRole, entry.get("id"))
            self.table.setItem(row, 0, item)
            self.table.setItem(row, 1, QTableWidgetItem(format_time(entry.get("deleted"))))
            self.table.setItem(row, 2, QTableWidgetItem(format_size(entry.get("size", 0))))

    def selected_id(self) -> str | None:
        row = self.table.currentRow()
        item = self.table.item(row, 0) if row >= 0 else None
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    def restore_selected(self):
        value = self.selected_id()
        if value:
            self.restore_requested.emit(value)

    def purge_selected(self):
        value = self.selected_id()
        if value:
            self.purge_requested.emit(value)
