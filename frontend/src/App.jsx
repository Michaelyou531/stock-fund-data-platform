import { useState } from "react";
import {
  Search,
  Database,
  TrendingUp,
  Sparkles,
  Activity,
  BarChart3,
  Bot,
  Play,
} from "lucide-react";

const API_BASE = "http://127.0.0.1:8000";

export default function App() {
  const [question, setQuestion] = useState(
    "告诉我平安银行最近上涨的交易日都有哪几天"
  );
  const [outputFormat, setOutputFormat] = useState("json");

  const [summary, setSummary] = useState("");
  const [rows, setRows] = useState([]);
  const [parsedQuery, setParsedQuery] = useState(null);
  const [matchedStocks, setMatchedStocks] = useState([]);
  const [loading, setLoading] = useState(false);

  const [maxStockCount, setMaxStockCount] = useState(100);
  const [days, setDays] = useState(30);
  const [sleepSeconds, setSleepSeconds] = useState(0.5);
  const [industry, setIndustry] = useState("");

  const [collecting, setCollecting] = useState(false);
  const [collectMessage, setCollectMessage] = useState("");

  const [realtimeCode, setRealtimeCode] = useState("000001.SZ");
  const [realtimeLatest, setRealtimeLatest] = useState(null);
  const [realtimeHistory, setRealtimeHistory] = useState([]);
  const [realtimeLoading, setRealtimeLoading] = useState(false);
  const [realtimeMessage, setRealtimeMessage] = useState("");

  async function handleAiSearch() {
    if (!question.trim()) {
      setSummary("请输入查询内容。");
      return;
    }

    setLoading(true);
    setSummary("");
    setRows([]);
    setParsedQuery(null);
    setMatchedStocks([]);

    try {
      const res = await fetch(`${API_BASE}/stock/ai/search`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          question,
          output_format: outputFormat,
        }),
      });

      const data = await res.json();

      if (!res.ok) {
        setSummary(data.detail || "查询失败，请检查后端服务。");
        return;
      }

      if (data.content) {
        setSummary(data.content);
      } else if (data.summary) {
        setSummary(data.summary);
      } else if (data.success) {
        setSummary("查询完成。");
      } else {
        setSummary(data.message || data.error || "查询未成功。");
      }

      setRows(data.data || []);
      setParsedQuery(data.parsed_query || null);
      setMatchedStocks(data.matched_stocks || []);
    } catch (err) {
      setSummary(`查询失败：${err.message}`);
    } finally {
      setLoading(false);
    }
  }

  async function handleBatchFetch() {
    setCollecting(true);
    setCollectMessage("");

    try {
      const res = await fetch(`${API_BASE}/task/batch-fetch`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          max_stock_count: Number(maxStockCount),
          days: Number(days),
          sleep_seconds: Number(sleepSeconds),
          industry: industry || null,
        }),
      });

      const data = await res.json();

      if (!res.ok) {
        setCollectMessage(data.detail || "批量采集失败。");
        return;
      }

      if (data.success) {
        setCollectMessage(data.message || "批量采集完成。");
      } else {
        setCollectMessage(data.message || "批量采集失败。");
      }
    } catch (err) {
      setCollectMessage(`批量采集失败：${err.message}`);
    } finally {
      setCollecting(false);
    }
  }

  async function handleRealtimeQuery() {
  if (!realtimeCode.trim()) {
    setRealtimeMessage("请输入股票代码，例如 000001.SZ");
    return;
  }

  setRealtimeLoading(true);
  setRealtimeMessage("");
  setRealtimeLatest(null);
  setRealtimeHistory([]);

  try {
    const code = realtimeCode.trim();

    const queryRes = await fetch(
      `${API_BASE}/stock/realtime/query?ts_code=${encodeURIComponent(code)}`
    );

    const queryData = await queryRes.json();

    if (!queryRes.ok || !queryData.success) {
      setRealtimeMessage(queryData.message || "实时行情查询失败。");
      return;
    }

    setRealtimeLatest(queryData.data);

    const historyRes = await fetch(
      `${API_BASE}/stock/realtime/history?ts_code=${encodeURIComponent(
        code
      )}&limit=10`
    );

    const historyData = await historyRes.json();

    setRealtimeHistory(Array.isArray(historyData) ? historyData : []);
    setRealtimeMessage("实时行情查询完成。");
  } catch (err) {
    setRealtimeMessage(`实时行情查询失败：${err.message}`);
  } finally {
    setRealtimeLoading(false);
  }
}

  const outputOptions = [
    { label: "JSON 输出", value: "json" },
    { label: "文本输出", value: "text" },
    { label: "表格输出", value: "table" },
  ];

  return (
    <div className="page-shell">
      <div className="ambient ambient-blue" />
      <div className="ambient ambient-purple" />
      <div className="ambient ambient-cyan" />

      <main className="page-container">
        <section className="hero-card">
          <div className="hero-left">
            <div className="pill">
              <Sparkles size={18} />
              <span>Stock &amp; Fund Data Acquisition System</span>
            </div>

            <h1 className="hero-title">
              股票基金数据资料
              <span>智能获取系统</span>
            </h1>

            <p className="hero-desc">
              集成 Tushare / AkShare 数据访问、基于 Ollama 的自然语言查询与
              本地行情快照；周期采样需单独运行轮询脚本。
            </p>

            <div className="hero-stats">
              <div className="stat-card">
                <strong>2</strong>
                <span>Tushare / AkShare</span>
              </div>
              <div className="stat-card">
                <strong>脚本</strong>
                <span>周期快照采集</span>
              </div>
              <div className="stat-card">
                <strong>AI</strong>
                <span>自然语言查询</span>
              </div>
            </div>
          </div>

          <div className="hero-right">
            <p className="status-label">后端技术组件</p>
            <h2>FastAPI</h2>

            <div className="status-list">
              <StatusItem icon={Activity} name="默认数据库" status="SQLite" />
              <StatusItem icon={Bot} name="自然语言查询" status="Ollama 集成" />
              <StatusItem
                icon={Database}
                name="批量采集接口"
                status="按需执行"
              />
            </div>
          </div>
        </section>

        <section className="grid-main">
          <section className="panel ai-panel">
            <PanelTitle
              icon={Search}
              color="blue"
              title="AI 自然语言查询"
              subtitle="把用户问题转换为结构化查询条件"
            />

            <textarea
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              className="query-input"
              placeholder="例如：查询最近上涨超过5%的银行股"
            />

            <div className="action-row">
              <div className="format-buttons">
                {outputOptions.map((item) => (
                  <button
                    key={item.value}
                    onClick={() => setOutputFormat(item.value)}
                    className={
                      outputFormat === item.value
                        ? "format-btn active"
                        : "format-btn"
                    }
                  >
                    {item.label}
                  </button>
                ))}
              </div>

              <button
                onClick={handleAiSearch}
                disabled={loading}
                className="primary-btn"
              >
                <Play size={18} />
                {loading ? "查询中..." : "开始查询"}
              </button>
            </div>
          </section>

          <section className="panel collect-panel">
            <PanelTitle
              icon={Database}
              color="green"
              title="数据采集配置"
              subtitle="可控范围批量采集"
            />

            <div className="form-stack">
              <Field label="股票数量">
                <input
                  type="number"
                  value={maxStockCount}
                  onChange={(e) => setMaxStockCount(e.target.value)}
                />
              </Field>

              <Field label="采集天数">
                <input
                  type="number"
                  value={days}
                  onChange={(e) => setDays(e.target.value)}
                />
              </Field>

              <Field label="采集间隔（秒）">
                <input
                  type="number"
                  step="0.1"
                  value={sleepSeconds}
                  onChange={(e) => setSleepSeconds(e.target.value)}
                />
              </Field>

              <Field label="行业筛选">
                <select
                  value={industry}
                  onChange={(e) => setIndustry(e.target.value)}
                >
                  <option value="">全部行业</option>
                  <option value="银行">银行</option>
                  <option value="房地产">房地产</option>
                  <option value="科技">科技</option>
                  <option value="医药">医药</option>
                </select>
              </Field>

              <button
                onClick={handleBatchFetch}
                disabled={collecting}
                className="collect-btn"
              >
                {collecting ? "采集中..." : "开始采集"}
              </button>

              {collectMessage && (
                <div className="collect-message">{collectMessage}</div>
              )}
            </div>
          </section>
        </section>

        <section className="grid-sub">
          <section className="panel summary-panel">
            <PanelTitle
              icon={TrendingUp}
              color="orange"
              title="AI 分析摘要"
              subtitle="基于查询结果生成保守摘要"
            />

            <div className="summary-box">
              {summary || "AI 摘要将在查询后显示。"}
            </div>
          </section>

          <section className="overview-card">
            <div className="overview-title">
              <BarChart3 size={26} />
              <h2>数据概览</h2>
            </div>

            <div className="overview-grid">
              <Metric value={matchedStocks.length || "-"} label="匹配股票" />
              <Metric value={rows.length} label="查询结果" />
              <Metric
                value={parsedQuery?.condition_type || "-"}
                label="查询条件"
              />
              <Metric value={outputFormat.toUpperCase()} label="输出格式" />
            </div>
          </section>
        </section>

        <section className="panel realtime-panel">
          <div className="realtime-header">
            <PanelTitle
              icon={Activity}
              color="blue"
              title="实时行情查询"
              subtitle="通过后端按需获取并保存行情快照"
            />

            <div className="realtime-controls">
              <input
                value={realtimeCode}
                onChange={(e) => setRealtimeCode(e.target.value)}
                placeholder="例如：000001.SZ"
              />

              <button
                onClick={handleRealtimeQuery}
                disabled={realtimeLoading}
                className="primary-btn"
              >
                <Play size={18} />
                {realtimeLoading ? "查询中..." : "查询实时行情"}
              </button>
            </div>
          </div>

          {realtimeMessage && (
            <div className="realtime-message">{realtimeMessage}</div>
          )}

          <div className="realtime-grid">
            <div className="realtime-latest-card">
              <p>最新价格</p>
              <strong>{realtimeLatest ? realtimeLatest.price : "--"}</strong>
              <span>
                {realtimeLatest
                  ? `${realtimeLatest.ts_code} · ${realtimeLatest.name || ""}`
                  : "暂无数据"}
              </span>
            </div>

            <div className="realtime-latest-card">
              <p>成交时间</p>
              <strong>{realtimeLatest ? realtimeLatest.time : "--"}</strong>
              <span>
                成交量：{realtimeLatest ? realtimeLatest.volume : "--"}
              </span>
            </div>

            <div className="realtime-latest-card">
              <p>成交额</p>
              <strong>{realtimeLatest ? realtimeLatest.amount : "--"}</strong>
              <span>来自本地实时快照表</span>
            </div>
          </div>

          <div className="table-wrapper realtime-table">
            <table>
              <thead>
                <tr>
                  <th>股票代码</th>
                  <th>时间</th>
                  <th>价格</th>
                  <th>成交量</th>
                  <th>成交额</th>
                </tr>
              </thead>

              <tbody>
                {realtimeHistory.length === 0 && (
                  <tr>
                    <td colSpan="5" className="empty-cell">
                      暂无实时快照记录
                    </td>
                  </tr>
                )}

                {realtimeHistory.map((row, index) => (
                  <tr key={`${row.ts_code}-${row.time}-${index}`}>
                    <td className="code-cell">{row.ts_code}</td>
                    <td>{row.time}</td>
                    <td className="up-cell">{row.price}</td>
                    <td>{row.volume}</td>
                    <td>{row.amount}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        {parsedQuery && (
          <section className="panel parse-panel">
            <h2>AI 解析结果</h2>
            <pre>{JSON.stringify(parsedQuery, null, 2)}</pre>
          </section>
        )}

        <section className="panel result-panel">
          <div className="result-header">
            <div>
              <h2>查询结果</h2>
              <p>AI 查询返回的股票日线数据</p>
            </div>

            <span>共 {rows.length} 条记录</span>
          </div>

          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>股票代码</th>
                  <th>日期</th>
                  <th>收盘价</th>
                  <th>涨跌幅</th>
                  <th>成交量</th>
                  <th>成交额</th>
                </tr>
              </thead>

              <tbody>
                {rows.length === 0 && (
                  <tr>
                    <td colSpan="6" className="empty-cell">
                      暂无查询结果
                    </td>
                  </tr>
                )}

                {rows.map((row, index) => (
                  <tr key={`${row.ts_code}-${row.trade_date}-${index}`}>
                    <td className="code-cell">{row.ts_code}</td>
                    <td>{row.trade_date}</td>
                    <td>{row.close}</td>
                    <td
                      className={
                        Number(row.pct_chg) >= 0 ? "up-cell" : "down-cell"
                      }
                    >
                      {row.pct_chg}%
                    </td>
                    <td>{row.vol}</td>
                    <td>{row.amount}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </main>
    </div>
  );
}

function StatusItem({ icon: Icon, name, status }) {
  return (
    <div className="status-item">
      <div>
        <Icon size={20} />
        <span>{name}</span>
      </div>
      <strong>{status}</strong>
    </div>
  );
}

function PanelTitle({ icon: Icon, color, title, subtitle }) {
  return (
    <div className="panel-title">
      <div className={`icon-box ${color}`}>
        <Icon size={26} />
      </div>
      <div>
        <h2>{title}</h2>
        <p>{subtitle}</p>
      </div>
    </div>
  );
}

function Field({ label, children }) {
  return (
    <label className="field">
      <span>{label}</span>
      {children}
    </label>
  );
}

function Metric({ value, label }) {
  return (
    <div className="metric-card">
      <strong>{value}</strong>
      <span>{label}</span>
    </div>
  );
}
