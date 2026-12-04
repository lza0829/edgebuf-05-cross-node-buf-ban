"""跨节点串缓禁。

回执钉在边节点侧（节回表：回执号、节点号分列），入帧簿线侧不写回执，双写即错。
本节点写入成功时必须能核到串节点回执（节点号、环号、回执号）；
缺回执却把邻节点序写进本环即错（错码：跨节点串缓），后续改灌也必须先读到该回执。
改灌与建环同窗失败闭；回执半写拉起禁假本节点绿；
邻节点回执号贴本环时，本环停改灌后水位。
"""
from __future__ import annotations

import csv
import io

from app.modules import 边缓栈
from app.modules.边缓栈 import 边缓异常, 新号, 现在, 摘要, _环

粘贴键 = "peer-node-paste"
错码 = "跨节点串缓"


def 读节回(c, 节点号: str, 环号: str) -> dict:
    """改灌前先读回本节点本环当前窗的有效节回。"""
    环 = c.execute("SELECT * FROM 缓环仓 WHERE 环号=?", (环号,)).fetchone()
    if not 环:
        raise 边缓异常("缓环不存在")
    回 = c.execute(
        "SELECT * FROM 节回表 WHERE 节点号=? AND 环号=? AND 态='有效' AND 环窗=? "
        "ORDER BY 钉时 DESC LIMIT 1",
        (节点号, 环号, 环["建环窗"]),
    ).fetchone()
    if not 回:
        raise 边缓异常("无节回执")
    return dict(回)


def _记粘贴(c, 环, 帧节点前缀: str = "", 回执号: str = "") -> None:
    c.execute(
        "INSERT INTO 粘贴日志(记号,键,节点号,环号,帧节点前缀,回执号,错码,记时) "
        "VALUES(?,?,?,?,?,?,?,?)",
        (新号("贴"), 粘贴键, 环["节点号"], 环["环号"], 帧节点前缀, 回执号, 错码, 现在()),
    )


def 改灌(c, 环号: str = "环-节甲", 回执号: str = "", 帧们: list | None = None) -> dict:
    """持节回改灌本环；邻序粘贴即红，双线程对撞只许一笔成功。"""
    帧们 = [dict(f) for f in (帧们 or [])]
    环 = _环(c, 环号)
    if 环["态"] != "活":
        raise 边缓异常("环停改灌后水位")
    节 = c.execute("SELECT * FROM 边节点 WHERE 节点号=?", (环["节点号"],)).fetchone()
    if not 节 or 节["态"] != "在线":
        raise 边缓异常("离线拒入帧")
    if not 回执号:
        raise 边缓异常("缺节回执")
    回 = c.execute("SELECT * FROM 节回表 WHERE 回执号=?", (回执号,)).fetchone()
    if not 回:
        raise 边缓异常("无此节回执")
    if 回["节点号"] != 环["节点号"] or 回["环号"] != 环号:
        # 邻节点回执号贴本环：记红，本环停改灌后水位
        _记粘贴(c, 环, 回执号=回执号)
        c.execute("UPDATE 缓环仓 SET 态='停' WHERE 环号=?", (环号,))
        c.commit()
        raise 边缓异常(错码)
    if 回["态"] != "有效":
        raise 边缓异常("节回半截未发")
    if 回["环窗"] != 环["建环窗"]:
        # 改灌与建环同窗失败闭
        raise 边缓异常("节回同窗失败闭")
    本前缀 = 环["节点号"].encode("utf-8")
    for f in 帧们:
        前缀 = str(f.get("帧节点前缀", ""))
        if 前缀.encode("utf-8") != 本前缀:  # 字节级对拍
            _记粘贴(c, 环, 帧节点前缀=前缀, 回执号=回执号)
            c.commit()
            raise 边缓异常(错码)
    # 乐观对撞：同环同代只放一笔，败方空手
    碰 = c.execute(
        "UPDATE 缓环仓 SET 改灌代=改灌代+1 WHERE 环号=? AND 改灌代=? AND 态='活'",
        (环号, 环["改灌代"]),
    )
    if 碰.rowcount == 0:
        c.rollback()
        raise 边缓异常("改灌对撞空手")
    写入 = []
    for f in 帧们:
        环行 = _环(c, 环号)
        if 环行["已用"] >= 环行["容量"]:
            raise 边缓异常("满环拒新闸")
        序 = 环行["尾序"] + 1
        帧号 = 新号("帧")
        载荷 = str(f.get("载荷", "")) or f"{环['节点号']}:{序}"
        ts = 现在()
        c.execute(
            "INSERT INTO 入帧簿(帧号,节点号,环号,序,载荷摘要,态,入时,帧节点前缀) "
            "VALUES(?,?,?,?,?,?,?,?)",
            (帧号, 环["节点号"], 环号, 序, 摘要(载荷), "在环", ts, 环["节点号"]),
        )
        c.execute(
            "UPDATE 缓环仓 SET 已用=已用+1, 尾序=? WHERE 环号=?",
            (序, 环号),
        )
        c.execute(
            "UPDATE 水位钉 SET 悬空序=?, 钉时=? WHERE 环号=?",
            (序, ts, 环号),
        )
        写入.append({"帧号": 帧号, "序": 序})
    c.commit()
    return {"写入": 写入, "回执号": 回执号, "情览": 边缓栈.情览(c)}


def 粘贴日志行(c, 节点号: str | None = None) -> list[dict]:
    if 节点号:
        rows = c.execute(
            "SELECT * FROM 粘贴日志 WHERE 节点号=? ORDER BY 记时, 记号", (节点号,)
        ).fetchall()
    else:
        rows = c.execute("SELECT * FROM 粘贴日志 ORDER BY 记时, 记号").fetchall()
    return [dict(r) for r in rows]


def 粘贴日志CSV(c, 节点号: str | None = None) -> str:
    """样张：按节点号过滤的粘贴日志，可下载。"""
    列 = ["记号", "键", "节点号", "环号", "帧节点前缀", "回执号", "错码", "记时"]
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=列)
    w.writeheader()
    for r in 粘贴日志行(c, 节点号):
        w.writerow(r)
    return buf.getvalue()
