from pathlib import Path

import meta
import vaults.controller as controller
import vaults.vman as vman


class Backend:
    ctrl: controller.VaultController | None = None

    @classmethod
    def get_vaults(cls) -> list[dict]:
        return vman.ls_vaults()

    @classmethod
    def create_vault(cls, name: str, owner: str, password: str, hint: str | None):
        vman.create_vault(name, owner, password, hint)

    @classmethod
    def unlock(cls, vault: dict, password: str):
        path = meta.VAULTS_ROOT / vault["name"]
        new_ctrl = controller.VaultController(path, password)
        new_ctrl.initialize()
        cls.ctrl = new_ctrl

    @classmethod
    def lock(cls):
        cls.ctrl = None

    @classmethod
    def is_open(cls) -> bool:
        return cls.ctrl is not None

    @classmethod
    def _require_open(cls) -> controller.VaultController:
        if cls.ctrl is None:
            raise RuntimeError("No vault is currently open")
        return cls.ctrl

    @classmethod
    def files(cls) -> list[dict]:
        return cls._require_open().ls()

    @classmethod
    def add_file(cls, source: str):
        cls._require_open().add(Path(source))

    @classmethod
    def export_file(cls, name: str, destination: str):
        cls._require_open().read(name, Path(destination))

    @classmethod
    def delete_file(cls, name: str):
        cls._require_open().delete(name)

    @classmethod
    def trash(cls) -> list[dict]:
        return cls._require_open().ls_trash()

    @classmethod
    def restore(cls, trash_id: str):
        cls._require_open().restore(trash_id)

    @classmethod
    def purge(cls, trash_id: str):
        cls._require_open().purge(trash_id)

    @staticmethod
    def get_vaults_root() -> Path:
        return meta.VAULTS_ROOT

    @staticmethod
    def set_vaults_root(path: str):
        target = Path(path).expanduser().resolve()
        if not target.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        if not target.is_dir():
            raise RuntimeError("Vault location is not a directory")
        meta.set_vaults_root(str(target))
