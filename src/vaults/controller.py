from pathlib import Path

import security.crypto as c
import util.fileIO as f
import util.time as t
import util.base64 as b64
import meta
import json
import security.uuid as u


class VaultController:
    def _set_paths(self, vault_path: Path):
        self.path = vault_path
        self.pubinfo_path = vault_path / meta.PUBINFO_FNAME
        self.privinfo_path = vault_path / meta.PRIVINFO_FNAME
        self.findex_path = vault_path / meta.FINDEX_FNAME
        self.content_path = vault_path / meta.CONTENT_NAME


    def __init__(self, vault_path: Path, password: str):
        self.password = password
        self._set_paths(vault_path)

    def _get_pubinfo(self) -> dict[str, str]:
        pubinfo_s = f.read_file(self.pubinfo_path).decode("UTF-8")
        return json.loads(pubinfo_s) 

    def _get_privinfo(self) -> dict[str, str]:
        encrypted = f.read_file(self.privinfo_path)
        data= c.unwrap_privdata(encrypted, self.pubinfo["salt"], self.password)
        self.master = b64.decode_base64(data["master"])
        return data

    def _get_findex(self) -> dict:
        ct = f.read_file(self.findex_path)
        return json.loads(c.decrypt_data(self.master, ct).decode("UTF-8"))

    def _save_findex(self):
        f.write_file(self.findex_path, c.encrypt_data(self.master, json.dumps(self.findex).encode("UTF-8")))

    def create(self, owner: str, soft: bool):
        if(self.path.exists()):
            if(soft):
                return
            raise RuntimeError("Vault already exists")        
        
        f.create_dir(self.path, False)
        f.create_file(self.privinfo_path)
        f.create_file(self.pubinfo_path)
        f.create_file(self.findex_path)
        f.create_dir(self.content_path, False)
        
        salt = c.generate_salt()
        
        pubinfo = {
                "salt": b64.encode_base64(salt),
                "version": meta.VERSION,
                "owner": owner
        }
        
        json.dump(pubinfo, open(self.pubinfo_path, "w"))
        mvk = c.generate_master_key()
        
        epoch = t.current_epoch_seconds()
        
        privinfo = {
                "creation_time": str(epoch),
                "last_modified": str(epoch),
                "master": b64.encode_base64(mvk)
            }
        
        findex_data =c.encrypt_data(mvk, "{}".encode("UTF-8"))
        f.write_file(self.findex_path, findex_data)
        encr = c.wrap_privdata(privinfo, salt, self.password)
        f.write_file(self.privinfo_path, encr)

    def initialize(self):
        if(not self.path.exists()):
            raise RuntimeError("The vault does not exist")

        if(not self.path.is_dir()):
            raise RuntimeError("The vault is not a directory")

        if((not self.findex_path.exists()) or (not self.pubinfo_path.exists()) or (not self.privinfo_path.exists()) or (not self.content_path.exists())):
            raise RuntimeError("Not a valid vault - configuration files missing")

        pubinf = self._get_pubinfo()
        self.pubinfo = {
                "salt": b64.decode_base64(pubinf["salt"]),
                "version": int(pubinf["version"]),
                "owner": pubinf["owner"]
            }
        

        prinf =  self._get_privinfo()
        self.privinfo = {
            "creation_time": int(prinf["creation_time"]),
            "last_modified": int(prinf["last_modified"]),
            "master": b64.decode_base64(prinf["master"])
        }

        self.findex = self._get_findex()

    def add(self, src: Path):
        if not src.is_file():
            raise RuntimeError("Not a file")

        data = f.read_file(src)
        ciphertext = c.encrypt_data(self.master, data)

        fid = u.make_uuid()
        blob_path = self.content_path / f"{fid}.blob"

        if blob_path.exists():
            raise RuntimeError("File already exists")

        entry = {
            "name": src.name,
            "blob": fid,
            "size": len(data),
            "added": t.current_epoch_seconds()
        }

        self.findex[src.name] = entry

        f.write_file(blob_path, ciphertext)

        try:
            self._save_findex()
        except Exception:
            blob_path.unlink(missing_ok=True)
            raise

    def read(self, name: str, dest: Path):
        if name not in self.findex:
            raise RuntimeError("File not in vault")

        entry = self.findex[name]
        blob = entry["blob"]

        if not isinstance(blob, str) or Path(blob).name != blob:
            raise RuntimeError("Invalid file entry")

        blob_path = self.content_path / f"{blob}.blob"

        if not blob_path.is_file():
            raise RuntimeError("Blob not found")

        if dest.exists():
            raise RuntimeError("Destination already exists")

        encrypted = f.read_file(blob_path)
        decrypted = c.decrypt_data(self.master, encrypted)

        f.write_file(dest, decrypted)

    def ls(self) -> list:
        return list(self.findex.values())

    def delete(self, name: str):
        if(not(name in self.findex)):
            raise RuntimeError("File is not in the vault")
        entry = self.findex[name]
        fpath: Path = self.content_path / (entry["blob"] + ".blob")
        if (not fpath.is_file()):
            raise RuntimeError("File does not exist")
        fpath.unlink()
        del self.findex[name]
        self._save_findex()
