from pathlib import Path

def database_path(root:Path ,database_id:str) -> Path:
    return root / database_id / f"{database_id}.sqlite"