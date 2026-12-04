import React, { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { api } from "../api.js";

export default function 缓核对() {
  const [k, setK] = useState(null);
  const [错, set错] = useState("");
  const [参] = useSearchParams();
  const 绑回 = 参.get("回执号") || "";
  const 刷 = () => api("/api/缓核对").then(setK).catch((e) => set错(e.message));
  useEffect(() => { 刷(); }, []);
  const 半截 = async () => {
    set错("");
    try {
      await api("/api/半截清缓", { method: "POST", body: "{}" });
      刷();
    } catch (e) { set错(e.message); }
  };
  return (
    <div className="卡">
      <h2>缓核对</h2>
      <div className="行">
        <button className="珀" onClick={刷}>再核一次</button>
        <button className="次" onClick={半截}>半截清缓</button>
      </div>
      {绑回 && <p>绑回号：{绑回}</p>}
      {错 && <div className="错">{错}</div>}
      {k && (
        <ul className="徽">
          <li><b>{k.核对位}</b><span>核对位</span></li>
          <li><b>{String(k.环占用对齐)}</b><span>环占用对齐</span></li>
          <li><b>{String(k.水位未越尾)}</b><span>水位未越尾</span></li>
          <li><b>{String(k.半截脏)}</b><span>半截脏</span></li>
          <li><b>{k.云落行}</b><span>云落行</span></li>
        </ul>
      )}
      {k && k.环核 && (
        <table>
          <thead>
            <tr><th>环号</th><th>节点号</th><th>环态</th><th>回执有无</th><th>帧节点前缀</th><th>核对点</th></tr>
          </thead>
          <tbody>
            {k.环核.map((x) => (
              <tr key={x.环号} className={x.异前缀 && x.异前缀.length ? "红" : ""}>
                <td>{x.环号}</td>
                <td>{x.节点号}</td>
                <td>{x.环态}</td>
                <td>{x.回执有无}</td>
                <td>{(x.帧节点前缀 || []).join("、") || "（空）"}</td>
                <td>{Object.entries(x.核对点).map(([kk, vv]) => `${kk}${vv ? "✓" : "✗"}`).join(" ")}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
