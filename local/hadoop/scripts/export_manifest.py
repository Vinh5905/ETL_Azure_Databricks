"""Kiểm manifest giao dịch product v1 và số giao dịch ở từng scale."""

import argparse
import json
from pathlib import Path

SCALES = (10, 25, 50, 100)


def counts(root: Path) -> dict[int, int]:
    manifest = json.loads((root / "_manifest.json").read_text(encoding="utf-8"))
    if manifest.get("data_version") != "v1":
        raise ValueError("Cần manifest export v1")
    result = {scale: manifest["product"][str(scale)] for scale in SCALES}
    if any(type(count) is not int or count < 1 for count in result.values()):
        raise ValueError("Số giao dịch product phải là số nguyên dương")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    for scale, expected in counts(args.root).items():
        shards = sorted((args.root / "product" / f"scale={scale}").glob("*.txt"))
        if not shards or any(not shard.is_file() for shard in shards):
            raise SystemExit(f"Không có shard .txt hợp lệ tại scale {scale}")
        actual = 0
        for shard in shards:
            with shard.open("rb") as lines:
                for line in lines:
                    if not line.strip():
                        raise SystemExit(f"Dòng giao dịch trống trong {shard}")
                    actual += 1
        if actual != expected:
            raise SystemExit(f"Scale {scale}: có {actual} giao dịch, manifest yêu cầu {expected}")
        print(scale, actual)


if __name__ == "__main__":
    main()
