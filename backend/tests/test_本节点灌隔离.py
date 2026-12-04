from pathlib import Path
import json
import os
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ["数据目录"] = str(ROOT / "data-smoke")


from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402

料袋 = Path(__file__).resolve().parents[2] / "fixtures"


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def 袋(名, 键):
    return json.loads((料袋 / 名 / f"{键}.json").read_text(encoding="utf-8"))


def test_先邻序粘贴红(client):
    """节乙帧序贴进环-节甲：先红。"""
    client.post("/api/清场归零")
    回 = client.get("/api/节回", params={"节点号": "节甲", "环号": "环-节甲"}).json()
    样 = 袋("xnode_paste", "node-A")
    r = client.post(
        "/api/改灌",
        json={"环号": 样["环号"], "回执号": 回["回执号"], "帧": 样["帧"]},
    )
    assert r.status_code == 400
    assert r.json()["detail"] == 样["望错码"] == "跨节点串缓"


def test_再本节点灌隔离绿(client):
    """节甲节乙各有环，各灌各的；本环帧节点前缀禁止出现邻节点。"""
    client.post("/api/清场归零")
    r = client.post("/api/灌一撮帧", json={"条数": 3, "环号": "环-节甲"})
    assert r.status_code == 200
    r = client.post("/api/灌一撮帧", json={"条数": 2, "环号": "环-节乙"})
    assert r.status_code == 200
    # 字节级对拍：本环帧节点前缀禁止出现节乙
    帧们 = client.get("/api/列表/入帧簿").json()
    甲环 = [f for f in 帧们 if f["环号"] == "环-节甲"]
    乙环 = [f for f in 帧们 if f["环号"] == "环-节乙"]
    assert len(甲环) == 3 and len(乙环) == 2
    for f in 甲环:
        assert f["帧节点前缀"].encode("utf-8") == "节甲".encode("utf-8")
        assert "节乙" not in f["帧节点前缀"]
    for f in 乙环:
        assert f["帧节点前缀"].encode("utf-8") == "节乙".encode("utf-8")
        assert "节甲" not in f["帧节点前缀"]
    # 写入成功必须能核到串节点回执：节点号、环号、回执号分列
    for 节点号, 环号 in (("节甲", "环-节甲"), ("节乙", "环-节乙")):
        回 = client.get("/api/节回", params={"节点号": 节点号, "环号": 环号}).json()
        assert 回["节点号"] == 节点号
        assert 回["环号"] == 环号
        assert 回["回执号"].startswith("节回-")
    # 持回执改灌本节点样帧（料袋 xnode_ok）→ 绿
    for 键, 节点号, 环号 in (("node-A", "节甲", "环-节甲"), ("node-B", "节乙", "环-节乙")):
        样 = 袋("xnode_ok", 键)
        回 = client.get("/api/节回", params={"节点号": 节点号, "环号": 环号}).json()
        r = client.post(
            "/api/改灌",
            json={"环号": 样["环号"], "回执号": 回["回执号"], "帧": 样["帧"]},
        )
        assert r.status_code == 200
        assert len(r.json()["写入"]) == len(样["帧"])
    # 改灌进的帧仍带本节点前缀
    帧们 = client.get("/api/列表/入帧簿").json()
    for f in 帧们:
        if f["环号"] == "环-节甲":
            assert "节乙" not in f["帧节点前缀"]
    情 = client.get("/api/情览").json()
    assert 情["节甲绿"] == "绿"
    assert 情["节乙绿"] == "绿"
    # 缓核对吐节点号、回执有无、帧节点前缀、核对点
    k = client.get("/api/缓核对").json()
    assert k["核对位"] == "通过"
    核 = {x["环号"]: x for x in k["环核"]}
    assert 核["环-节甲"]["节点号"] == "节甲"
    assert 核["环-节甲"]["回执有无"] == "有"
    assert set(核["环-节甲"]["帧节点前缀"]) == {"节甲"}
    assert all(核["环-节甲"]["核对点"].values())
    assert 核["环-节乙"]["节点号"] == "节乙"
    assert set(核["环-节乙"]["帧节点前缀"]) == {"节乙"}


def test_改灌与建环同窗失败闭(client):
    """重建环后旧节回出窗，持旧回执改灌失败闭。"""
    client.post("/api/清场归零")
    旧回 = client.get("/api/节回", params={"节点号": "节甲", "环号": "环-节甲"}).json()
    r = client.post("/api/建环", json={"节点号": "节甲"})
    assert r.status_code == 200
    新回 = client.get("/api/节回", params={"节点号": "节甲", "环号": "环-节甲"}).json()
    assert 新回["回执号"] != 旧回["回执号"]
    r = client.post(
        "/api/改灌",
        json={"环号": "环-节甲", "回执号": 旧回["回执号"], "帧": [{"帧节点前缀": "节甲"}]},
    )
    assert r.status_code == 400
    assert r.json()["detail"] == "节回同窗失败闭"
    # 持新回执改灌即通
    r = client.post(
        "/api/改灌",
        json={"环号": "环-节甲", "回执号": 新回["回执号"], "帧": [{"帧节点前缀": "节甲"}]},
    )
    assert r.status_code == 200
