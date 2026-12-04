import React, { useEffect, useState } from "react";
import { api } from "../api.js";

export default function 缓情屏() {
  const [情, set情] = useState(null);
  const [错, set错] = useState("");
  const 刷 = () => api("/api/情览").then(set情).catch((e) => set错(e.message));
  useEffect(() => { 刷(); }, []);
  const 跑 = async (path, body) => {
    set错("");
    try {
      const r = await api(path, { method: "POST", body: body ? JSON.stringify(body) : "{}" });
      set情(r.情览 || (await api("/api/情览")));
    } catch (e) { set错(e.message); }
  };
  const 贴样 = async (邻) => {
    set错("");
    try {
      // 改灌前先读到本节点本环的节回
      const 回 = await api("/api/节回?节点号=节甲&环号=环-节甲");
      const 帧 = 邻
        ? [{ 帧节点前缀: "节乙", 载荷: "节乙:剪贴:1" }]
        : [{ 帧节点前缀: "节甲", 载荷: "节甲:样帧:1" }];
      const r = await api("/api/改灌", {
        method: "POST",
        body: JSON.stringify({ 环号: "环-节甲", 回执号: 回.回执号, 帧 }),
      });
      set情(r.情览 || (await api("/api/情览")));
    } catch (e) { set错(e.message); 刷(); }
  };
  return (
    <div className="卡">
      <h2>缓情屏</h2>
      <div className="行">
        <button className="次" onClick={() => 跑("/api/清场归零")}>清场归零</button>
        <button className="珀" onClick={() => 跑("/api/灌一撮帧", { 条数: 3 })}>灌一撮帧</button>
        <button className="珀" onClick={() => 贴样(false)}>改灌样帧</button>
        <button className="次" onClick={() => 贴样(true)}>贴邻序样帧</button>
        <button onClick={刷}>刷新</button>
      </div>
      <div className="行">
        <a className="钮" href="/api/粘贴日志下载?节点号=节甲" download>节甲粘贴日志</a>
        <a className="钮" href="/api/粘贴日志下载?节点号=节乙" download>节乙粘贴日志</a>
        <a className="钮" href="/api/粘贴日志下载" download>全部粘贴日志</a>
      </div>
      {错 && <div className="错">{错}</div>}
      {情 && (
        <ul className="徽">
          {Object.entries(情).map(([k, v]) => (
            <li key={k}><b>{String(v)}</b><span>{k}</span></li>
          ))}
        </ul>
      )}
    </div>
  );
}
