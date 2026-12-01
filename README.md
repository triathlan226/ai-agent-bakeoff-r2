# 比較三個不同 AI 桌面版：第二輪進階題目實測報告（1202-2 · 陳智文）

> **16:9 線上互動簡報舞台（GitHub Pages）**：`https://triathlan226.github.io/ai-agent-bakeoff-r2/`  
> 支援會議室 16:9 全螢幕投影（方向鍵 `←` `→` 翻頁、`1`–`6` 跳章節、`F` 全螢幕），單一畫面內直接檢視三家執行／完賽實拍介面，並現場試玩藍鵲 SMIL 動畫、石虎自動破關遊戲、3D 台灣街角模型、合歡山極光 Shader 與設計稿像素復刻！

- 🔗 **第一輪基礎題實測簡報**：`https://triathlan226.github.io/ai-agent-bakeoff/`

## 二輪實測設定與完賽紀錄（2026/12/01 晚間同機盲測）

| 完賽序 | AI 桌面整合介面 | 二輪模型與推理設定 | 完賽時間（總耗時 / 純任務） | 自修輪數 | 原始作品集 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 🥇 1 | **Google Antigravity（Agentic IDE）** | `Orchestrator Gemini 4 Neon High + Hydrogen High` | 19:55（**~31m** / 純任務 24m 06s · 早約 10m 開跑） | 8 輪 | [`antigravity/gallery.html`](./antigravity/gallery.html) · [`SUMMARY.md`](./antigravity/SUMMARY.md) |
| 🥈 2 | **OpenAI ChatGPT Desktop（Codex）** | `GPT-6.2 Sol（中 → 高）` | 20:15（**41m 12s** / 純任務 33m 30s） | 8 輪 | [`codex/gallery.html`](./codex/gallery.html) · [`SUMMARY.md`](./codex/SUMMARY.md) |
| 🥉 3 | **Anthropic Claude Desktop（Cowork）** | `Claude Opus 5.5（中 → 高）` | 20:28（**~55m** / 純任務 49m 37s） | 28 輪 | [`claude/gallery.html`](./claude/gallery.html) · [`SUMMARY.md`](./claude/SUMMARY.md) |

## 檔案結構說明

- [`index.html`](./index.html)：**主推薦分享方式** — 16:9 互動簡報舞台（含執行／完賽 UI 截圖高解析放大、標準答案對帳、8 題現場互動試玩與內建 Markdown 閱讀器）。
- [`1202-2_三大AI桌面版進階題目比較_陳智文.pptx`](./1202-2_三大AI桌面版進階題目比較_陳智文.pptx)：**離線備援簡報** — 8 頁 16:9 原生可編輯 PowerPoint 簡報檔。
- [`PROMPT.md`](./PROMPT.md)：第二輪 8 道進階題全自動測試指令。
- [`codex/`](./codex/)、[`antigravity/`](./antigravity/)、[`claude/`](./claude/)：三家 AI 自主產出的完整 8 項成果與執行日誌（原始檔案零修改）。
