from pathlib import Path
import csv
import io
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


def test_邻序贴本环即红(client):
    """剪贴板里节乙的帧序贴进环-节甲：错码跨节点串缓，一帧不进。"""
    client.post("/api/清场归零")
    回 = client.get("/api/节回", params={"节点号": "节甲", "环号": "环-节甲"}).json()
    样 = 袋("xnode_paste", "node-A")
    assert 样["望错码"] == "跨节点串缓"
    r = client.post(
        "/api/改灌",
        json={"环号": 样["环号"], "回执号": 回["回执号"], "帧": 样["帧"]},
    )
    assert r.status_code == 400
    assert r.json()["detail"] == "跨节点串缓"
    # 本环帧节点前缀禁止出现节乙（字节级对拍）
    帧们 = client.get("/api/列表/入帧簿").json()
    for f in 帧们:
        if f["环号"] == "环-节甲":
            assert f["帧节点前缀"].encode("utf-8") != "节乙".encode("utf-8")
            assert "节乙" not in f["帧节点前缀"]
    # 粘贴日志键 peer-node-paste
    志 = client.get("/api/列表/粘贴日志").json()
    红 = [x for x in 志 if x["节点号"] == "节甲"]
    assert len(红) == 1
    assert 红[0]["键"] == "peer-node-paste"
    assert 红[0]["错码"] == "跨节点串缓"
    assert 红[0]["帧节点前缀"] == "节乙"
    assert 红[0]["环号"] == "环-节甲"


def test_邻回执贴本环停改灌后水位(client):
    """邻节点回执号贴本环：本环停改灌后水位，邻环不伤。"""
    client.post("/api/清场归零")
    client.post("/api/灌一撮帧", json={"条数": 2, "环号": "环-节甲"})
    回乙 = client.get("/api/节回", params={"节点号": "节乙", "环号": "环-节乙"}).json()
    r = client.post(
        "/api/改灌",
        json={"环号": "环-节甲", "回执号": 回乙["回执号"], "帧": [{"帧节点前缀": "节甲"}]},
    )
    assert r.status_code == 400
    assert r.json()["detail"] == "跨节点串缓"
    志 = client.get("/api/列表/粘贴日志").json()
    assert any(
        x["键"] == "peer-node-paste" and x["回执号"] == 回乙["回执号"] for x in 志
    )
    # 本环停改灌后水位
    回甲 = [x for x in client.get("/api/列表/节回表").json() if x["节点号"] == "节甲"][0]
    r = client.post(
        "/api/改灌",
        json={"环号": "环-节甲", "回执号": 回甲["回执号"], "帧": [{"帧节点前缀": "节甲"}]},
    )
    assert r.status_code == 400
    r = client.post("/api/灌一撮帧", json={"条数": 1, "环号": "环-节甲"})
    assert r.status_code == 400
    r = client.post("/api/钉确认水位", json={"环号": "环-节甲"})
    assert r.status_code == 400
    # 邻环不受影响
    r = client.post("/api/灌一撮帧", json={"条数": 1, "环号": "环-节乙"})
    assert r.status_code == 200


def test_粘贴日志按节点过滤下载(client):
    """样张：粘贴日志按节点号过滤可下载。"""
    client.post("/api/清场归零")
    for 键, 节点号 in (("node-A", "节甲"), ("node-B", "节乙")):
        样 = 袋("xnode_paste", 键)
        回 = client.get("/api/节回", params={"节点号": 节点号, "环号": 样["环号"]}).json()
        r = client.post(
            "/api/改灌",
            json={"环号": 样["环号"], "回执号": 回["回执号"], "帧": 样["帧"]},
        )
        assert r.status_code == 400
        assert r.json()["detail"] == 样["望错码"]
    r = client.get("/api/粘贴日志下载", params={"节点号": "节甲"})
    assert r.status_code == 200
    assert "attachment" in r.headers["content-disposition"]
    行 = list(csv.DictReader(io.StringIO(r.text.lstrip("\ufeff"))))
    assert len(行) == 1
    assert all(x["节点号"] == "节甲" for x in 行)
    assert all(x["键"] == "peer-node-paste" for x in 行)
    assert all(x["错码"] == "跨节点串缓" for x in 行)
    r = client.get("/api/粘贴日志下载", params={"节点号": "节乙"})
    行 = list(csv.DictReader(io.StringIO(r.text.lstrip("\ufeff"))))
    assert len(行) == 1
    assert all(x["节点号"] == "节乙" for x in 行)
    r = client.get("/api/粘贴日志下载")
    行 = list(csv.DictReader(io.StringIO(r.text.lstrip("\ufeff"))))
    assert {x["节点号"] for x in 行} == {"节甲", "节乙"}
