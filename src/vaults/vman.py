import meta
from pathlib import Path
import util.fileIO as f
import json
import vaults.controller as c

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

def create_vault(name: str, owner: str, password: str):
    v = c.VaultController(meta.VAULTS_ROOT / name, password)
    v.create(owner, False)
    