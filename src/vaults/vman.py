import meta
from pathlib import Path
import util.fileIO as f
import json
import vaults.controller as c
import shutil

def get_pubinfo(vault_path: Path) -> dict | None:
    ppath = vault_path / meta.PUBINFO_FNAME
    if(vault_path.is_dir() and (ppath).is_file()):
        try:
            pubinfo_s = f.read_file(ppath).decode("UTF-8")
            return json.loads(pubinfo_s)
        except Exception:
            pass 
    return None



def ls_vaults() -> list[dict]:
    vaults: list[tuple[str, str]] = []
    for item in meta.VAULTS_ROOT.iterdir():
        pubinfo = get_pubinfo(item)
        if pubinfo is not None:
            pubinfo["name"] = item.name
            vaults.append(pubinfo)
    return vaults

def create_vault(name: str, owner: str, password: str, hint: str):
    v = c.VaultController(meta.VAULTS_ROOT / name, password)
    v.create(owner, hint, False)

def zip_vault(name: str, dest: str):
    print("zipping", name, "into", dest)
    shutil.make_archive((Path(dest)/name).absolute(), "zip", root_dir=meta.VAULTS_ROOT/name, )