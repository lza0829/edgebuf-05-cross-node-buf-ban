"""真双线程同改甲环对撞：只许一笔成功，败方空手。"""
from pathlib import Path
import os
import sys
import tempfile
import threading

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
os.environ["数据目录"] = tempfile.mkdtemp(prefix="边缓对撞-")

from app import seed  # noqa: E402
from app.db import 连接  # noqa: E402
from app.modules import 边缓栈, 跨节点串缓禁  # noqa: E402


def main() -> int:
    seed.初始化库()
    c = 连接()
    try:
        边缓栈.清场归零(c)
        回 = 跨节点串缓禁.读节回(c, "节甲", "环-节甲")
    finally:
        c.close()
    回执号 = 回["回执号"]
    帧 = [{"帧节点前缀": "节甲", "载荷": "节甲:对撞样帧"}]
    障 = threading.Barrier(2)
    果 = {}

    def 冲(名):
        障.wait()
        cc = 连接()
        try:
            果[名] = ("成", 跨节点串缓禁.改灌(cc, "环-节甲", 回执号, 帧))
        except 边缓栈.边缓异常 as e:
            果[名] = ("败", str(e))
        finally:
            cc.close()

    线们 = [threading.Thread(target=冲, args=(名,)) for 名 in ("甲线", "乙线")]
    for t in 线们:
        t.start()
    for t in 线们:
        t.join()

    成 = [k for k, (态, _) in 果.items() if 态 == "成"]
    败 = [k for k, (态, _) in 果.items() if 态 == "败"]
    assert len(成) == 1 and len(败) == 1, f"对撞须一成一败，实际: {果}"
    败因 = 果[败[0]][1]
    assert "对撞" in 败因, f"败方须空手对撞，实际: {败因}"

    c = 连接()
    try:
        帧数 = c.execute(
            "SELECT COUNT(*) FROM 入帧簿 WHERE 环号='环-节甲' AND 态='在环'"
        ).fetchone()[0]
        代 = c.execute(
            "SELECT 改灌代 FROM 缓环仓 WHERE 环号='环-节甲'"
        ).fetchone()[0]
    finally:
        c.close()
    assert 帧数 == 1, f"只许一笔成功落环，实际 {帧数} 帧"
    assert 代 == 1, f"改灌代只许进一，实际 {代}"
    print(f"对撞通过：{成[0]} 成功一笔，{败[0]} 空手（{败因}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
