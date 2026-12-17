import base64
from pathlib import Path

def encoding_file(file: str | Path)-> str:
    data = Path(file).read_bytes()
    return base64.b64encode(data).decode('utf-8')

