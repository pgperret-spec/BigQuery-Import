from pathlib import Path

from app.models import ObjectConfig
from app.file_parser import parse_to_frames


def test_parse_csv(tmp_path: Path):
    p = tmp_path / "sample.csv"
    p.write_text("a,b\n1,2\n")
    cfg = ObjectConfig(object_name="sample", source_pattern="*", target_project="p")
    chunks = list(parse_to_frames(p, cfg))
    assert chunks[0].iloc[0]["a"] == "1"
