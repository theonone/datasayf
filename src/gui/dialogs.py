from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QPushButton,
    QLineEdit, QMessageBox,
)


def label(text: str, name: str | None = None) -> QLabel:
    widget = QLabel(text)
    if name:
        widget.setObjectName(name)
    return widget


def button(text: str, primary: bool = False) -> QPushButton:
    widget = QPushButton(text)
    if primary:
        widget.setObjectName("primary")
    return widget


class CreateVaultDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Create vault")
        self.setMinimumWidth(400)

        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.addWidget(label("Create a new vault", "title"))
        layout.addWidget(label("The vault will be created in your selected vault directory.", "subtitle"))

        form = QFormLayout()
        form.setSpacing(10)
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("My Vault")
        self.owner_input = QLineEdit()
        self.owner_input.setPlaceholderText("Your name")
        self.hint_input = QLineEdit()
        self.hint_input.setPlaceholderText("Optional password hint")
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_input = QLineEdit()
        self.confirm_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Password")
        self.confirm_input.setPlaceholderText("Confirm password")

        form.addRow("Name", self.name_input)
        form.addRow("Owner", self.owner_input)
        form.addRow("Password hint", self.hint_input)
        form.addRow("Password", self.password_input)
        form.addRow("Confirm", self.confirm_input)
        layout.addLayout(form)

        actions = QHBoxLayout()
        actions.addStretch()
        cancel = button("Cancel")
        create = button("Create vault", True)
        cancel.clicked.connect(self.reject)
        create.clicked.connect(self.validate)
        actions.addWidget(cancel)
        actions.addWidget(create)
        layout.addLayout(actions)

    def validate(self):
        name = self.name_input.text().strip()
        owner = self.owner_input.text().strip()
        password = self.password_input.text()
        if not name or not owner or not password:
            QMessageBox.warning(self, "Missing information", "Please fill in all fields.")
            return
        if password != self.confirm_input.text():
            QMessageBox.warning(self, "Password mismatch", "The passwords do not match.")
            return
        self.accept()

    def get_data(self) -> dict:
        return {
            "name": self.name_input.text().strip(),
            "owner": self.owner_input.text().strip(),
            "password": self.password_input.text(),
            "hint": self.hint_input.text().strip() or None,
        }


class UnlockDialog(QDialog):
    def __init__(self, vault: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Unlock vault")
        self.setMinimumWidth(390)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.addWidget(label(vault.get("name", "Vault"), "title"))
        layout.addWidget(label(f"Owner: {vault.get('owner') or 'Unknown'}", "subtitle"))

        # Public metadata is safe to display; the salt is deliberately excluded.
        version = vault.get("version")
        if version is not None:
            layout.addWidget(label(f"Format version: {version}"))
        hint = vault.get("hint")
        if hint:
            layout.addWidget(label(f"Password hint: {hint}"))

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Enter vault password")
        self.password_input.returnPressed.connect(self.accept)
        layout.addWidget(self.password_input)

        actions = QHBoxLayout()
        actions.addStretch()
        cancel = button("Cancel")
        unlock = button("Unlock", True)
        cancel.clicked.connect(self.reject)
        unlock.clicked.connect(self.accept)
        actions.addWidget(cancel)
        actions.addWidget(unlock)
        layout.addLayout(actions)

    def get_password(self) -> str:
        return self.password_input.text()
