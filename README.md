# 比較三個不同 AI 桌面版：二輪進階 8 題 ＋ 三輪 3D 機車環島實測報告（陳智文）

> **16:9 線上互動簡報舞台（GitHub Pages）**：`https://triathlan226.github.io/ai-agent-bakeoff-r2/`  
> 支援會議室 16:9 全螢幕投影（方向鍵 `←` `→` 翻頁、`1`–`7` 跳章節、`F` 全螢幕），單一畫面內直接切換檢視二／三輪實拍桌面介面，並現場試玩 **第三輪《騎遍福爾摩沙》3D 機車環島遊戲** 與 **第二輪 8 道進階成品**！

- 🔗 **第一輪基礎 8 題實測簡報**：`https://triathlan226.github.io/ai-agent-bakeoff/`

## 二、三輪實測設定與完賽紀錄（2026/12/01–12/02 同機盲測）

| 排名 | AI 桌面整合介面 | 模型與推理設定 | 二輪（8 題進階） | 三輪（09 騎遍福爾摩沙） | 入口連結 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 🥇 1 | **Google Antigravity（Agentic IDE）** | R2 `Orchestrator` · R3 `Gemini 4 Neon High` | **~31m**（純執行 24m 06s · 8 修） | **13m 10s**（1 修 · 原生 1080p 59.9fps） | [`三輪遊戲`](./antigravity/09_taiwan_ride/index.html) · [`二輪作品廊`](./antigravity/gallery.html) · [`SUMMARY.md`](./antigravity/SUMMARY.md) |
| 🥈 2 | **OpenAI ChatGPT Desktop（Codex）** | `GPT-6.2 Sol（高）` | **41m 12s**（8 修 · 0.05% 像素差） | **36m 01s**（離線打包 · S 級環島） | [`三輪遊戲`](./codex/09_taiwan_ride/index.html) · [`二輪作品廊`](./codex/gallery.html) · [`SUMMARY.md`](./codex/SUMMARY.md) |
| 🥉 3 | **Anthropic Claude Desktop（Cowork）** | `Claude Opus 5.5（高）` | **~55m**（28 修 · 23 項回歸測試） | **96m 18s**（18 修 · 3.8km 含支線車流） | [`三輪遊戲`](./claude/09_taiwan_ride/index.html) · [`二輪作品廊`](./claude/gallery.html) · [`SUMMARY.md`](./claude/SUMMARY.md) |

## 檔案結構說明

- [`index.html`](./index.html)：**主推薦分享方式** — 7 章節 16:9 互動簡報舞台（含二／三輪 UI 截圖高解析放大、標準答案對帳、三輪《騎遍福爾摩沙》現場自動環島與手動試玩、二輪 8 題對照與內建 Markdown 閱讀器）。
- [`1202-2_三大AI桌面版進階題目比較_陳智文.pptx`](./1202-2_三大AI桌面版進階題目比較_陳智文.pptx)：**離線備援簡報** — 10 頁 16:9 原生可編輯 PowerPoint 簡報檔（完整涵蓋二、三輪）。
- [`PROMPT.md`](./PROMPT.md) ／ [`PROMPT_R3.md`](./PROMPT_R3.md)：第二輪 8 題與第三輪《騎遍福爾摩沙》共用測試指令。
- [`codex/`](./codex/)、[`antigravity/`](./antigravity/)、[`claude/`](./claude/)：三家 AI 自主產出的完整 01–09 項成果與執行日誌（原始檔案零修改）。
