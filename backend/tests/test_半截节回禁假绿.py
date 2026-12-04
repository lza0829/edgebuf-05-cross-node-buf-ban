from pathlib import Path
import os
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ["数据目录"] = str(ROOT / "data-smoke")


from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402
from app import seed  # noqa: E402
from app.db import 连接  # noqa: E402


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_半截节回拉起本节点绿须空(client):
    """回执半写拉起禁假本节点绿：半截节回未发，拉起后本节点绿须空。"""
    client.post("/api/清场归零")
    assert client.get("/api/情览").json()["节甲绿"] == "绿"
    # 回执半写：节甲节回半截未发
    db = 连接()
    try:
        db.execute("UPDATE 节回表 SET 态='半截' WHERE 节点号='节甲'")
        db.commit()
    finally:
        db.close()
    # 拉起（重走启动初始化）：半截节回不得被假愈
    seed.初始化库()
    情 = client.get("/api/情览").json()
    assert 情["节甲绿"] == ""
    assert 情["节乙绿"] == "绿"
    # 节回号与节点号分列，半截态可核
    表 = client.get("/api/列表/节回表").json()
    甲回 = [x for x in 表 if x["节点号"] == "节甲"]
    assert len(甲回) == 1
    assert 甲回[0]["态"] == "半截"
    assert 甲回[0]["回执号"].startswith("节回-")
    # 禁假绿：缺有效节回，本节点灌帧被拒
    r = client.post("/api/灌一撮帧", json={"条数": 1, "环号": "环-节甲"})
    assert r.status_code == 400
    # 持半截节回改灌：失败闭
    r = client.post(
        "/api/改灌",
        json={
            "环号": "环-节甲",
            "回执号": 甲回[0]["回执号"],
            "帧": [{"帧节点前缀": "节甲"}],
        },
    )
    assert r.status_code == 400
    assert r.json()["detail"] == "节回半截未发"
    # 缓核对不放假：节甲环回执无
    k = client.get("/api/缓核对").json()
    assert k["核对位"] == "未过"
    核 = {x["环号"]: x for x in k["环核"]}
    assert 核["环-节甲"]["回执有无"] == "无"
    assert 核["环-节甲"]["核对点"]["回执齐"] is False
    assert 核["环-节乙"]["回执有无"] == "有"
    # 邻节点照常
    r = client.post("/api/灌一撮帧", json={"条数": 1, "环号": "环-节乙"})
    assert r.status_code == 200
