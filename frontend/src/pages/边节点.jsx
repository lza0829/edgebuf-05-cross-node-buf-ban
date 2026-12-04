import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api.js";

export default function 边节点() {
  const [rows, setRows] = useState([]);
  const [回, set回] = useState([]);
  const [错, set错] = useState("");
  const 刷 = () =>
    Promise.all([api("/api/列表/边节点"), api("/api/列表/节回表")])
      .then(([n, r]) => {
        setRows(n);
        set回(r);
      })
      .catch((e) => set错(e.message));
  useEffect(() => { 刷(); }, []);
  const 节回们 = (节点号) => 回.filter((x) => x.节点号 === 节点号);
  const 当回 = (节点号) => {
    const 们 = 节回们(节点号);
    return 们.find((x) => x.态 === "有效") || 们[0] || null;
  };
  const 绿 = (节点号) => {
    const 们 = 节回们(节点号);
    return 们.some((x) => x.态 === "有效") && !们.some((x) => x.态 === "半截") ? "绿" : "";
  };
  return (
    <div className="卡">
      <h2>边节点</h2>
      <div className="行"><button className="次" onClick={刷}>刷新</button></div>
      {错 && <div className="错">{错}</div>}
      <table>
        <thead>
          <tr><th>节点号</th><th>名</th><th>态</th><th>节回号</th><th>节回态</th><th>绿</th><th>入册时</th></tr>
        </thead>
        <tbody>
          {rows.map((r) => {
            const 回行 = 当回(r.节点号);
            return (
              <tr key={r.节点号}>
                <td>{r.节点号}</td>
                <td>{r.名}</td>
                <td>{r.态}</td>
                <td>
                  {回行 ? <Link to={`/缓核对?回执号=${回行.回执号}`}>{回行.回执号}</Link> : ""}
                </td>
                <td>{回行 ? 回行.态 : ""}</td>
                <td>{绿(r.节点号)}</td>
                <td>{r.入册时}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
