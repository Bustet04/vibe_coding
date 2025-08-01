from pathlib import Path

def resource_path(*parts) -> str:
    return str(Path(*parts))

def clamp(v, lo, hi):
    return max(lo, min(hi, v))
