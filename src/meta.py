import pathlib
import json


settings = {}
try:
    settings = json.load(open("settings.json", "r"))
except FileNotFoundError:
    settings = {"vaultRoot": None}
    json.dump(settings, open("settings.json", "w"))


VERSION = 2
PUBINFO_FNAME = ".pubinfo"
PRIVINFO_FNAME = ".privinfo"
FINDEX_FNAME = ".findex"
CONTENT_NAME = "content"
TRASH_NAME = "trash"
VAULTS_ROOT = (pathlib.Path().home() / "datasayf") if (settings["vaultRoot"] is None) else pathlib.Path(settings["vaultRoot"])

if(not VAULTS_ROOT.exists()):
    VAULTS_ROOT.mkdir(exist_ok=True)


# absPath exists and is valid
def set_vaults_root(absPath: str):
    global VAULTS_ROOT
    settings["vaultRoot"] = absPath
    VAULTS_ROOT = pathlib.Path(absPath)
    json.dump(settings, open("settings.json", "w"))