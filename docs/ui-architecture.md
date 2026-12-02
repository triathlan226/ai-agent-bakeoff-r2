# UI Architecture, User Journey & Visibility Plan — 二輪進階實測簡報舞台

## 1. 情境 Brief、受眾與情緒任務（Phase 1）
- **使用者與受眾（Persona & Audience）**：
  - **主講人**：陳智文（於會議室將筆電連接 16:9 螢幕，向同事說明三個 AI 桌面整合介面的實戰差異）。
  - **次要受眾**：會後點開 GitHub Pages 網址自行把玩小遊戲、3D 模型、極光 Shader 與查閱報告的同事。
- **任務分層（Task Model）**：
  - `primary_goal`：在單一 16:9 簡報舞台上，流暢講解 **ChatGPT Codex（Sol 6.2 高）、Google Antigravity（Neon + Hydrogen High）、Claude Desktop（Opus 5.5 高）** 在執行中／完賽後的介面差異，以及面對「隱藏測試與標準答案（Key）」時的真實表現，並一鍵在畫面內試玩 8 道進階成品。
  - `secondary_goal`：點擊放大實拍桌面截圖檢視細節（如對話內嵌 12 格拼圖、10 步動態清單、右側內建瀏覽器沙盒破圖），或切換檢視裁判程式 `check_r2.py` 產出的像素差異疊圖與抽樣影格。
  - `low_frequency_goal`：下載離線備援 `.pptx` 簡報，或跳轉回「第一輪基礎題簡報」對照。
  - `rare_goal`：檢視各家原始 `gallery.html`、`SUMMARY.md`、`RUN_LOG.md` 與原始考題 `PROMPT.md`。
- **情緒任務（Emotional Job）**：專業可信、節奏俐落、有憑有據（Calm, Objective, Evidence-Driven）——既有真實桌面截圖，又有獨立裁判腳本與標準答案背書，讓同事一眼看懂三套工具的定位。
- **避免語氣（Avoided Tone）**：避免廠商宣傳詞、避免把內部前端審查術語外露到畫面上、避免偏頗單一 AI。
- **語氣層級（Voice Register）**：實戰工程師對團隊同事的清晰拆解（精確指標＋直白結論）。

## 2. 使用者故事、旅程與狀態機（Phase 2）
### 簡報敘事旅程（7 章節 16:9 投影流）
1. **01 二三輪總覽（封面與三階段升級）**：說明一輪（基礎 8 題）→ 二輪（進階 8 題＋隱藏答案）→ 三輪（單一綜合大題《騎遍福爾摩沙》3D 機車環島）的演進，並呈現三家在二、三輪的模型設定與完賽時間。
2. **02 執行中介面差異（支援二輪／三輪切換）**：透過分段按鈕切換檢視二輪（8 題連跑）與三輪（單題大作）執行截圖，避免同頁堆疊 6 張圖。
3. **03 完賽交付與驗收介面（支援二輪／三輪切換）**：對照檔案膠囊＋`5 files changed` 審查卡（Antigravity）、網站啟動卡＋右側來源面板（Codex）、以及雙欄瀏覽器＋`背景資訊 81%` Context 橘色滿載側欄（Claude）。
4. **04 三輪耗時變化與標準答案對帳**：完整列出 01–09 九題耗時與修正輪數，並揭曉二輪 `key` 標準答案與三輪 1080p 畫質自適應策略差異。
5. **05 三輪重頭戲：《騎遍福爾摩沙》深度對決**：切換比對「白天公路與地標／夜晚雨天／紅燈路口與小地圖／環島結算」四組實機畫面，並可一鍵啟動 `?demo=1` 自動環島或手動騎乘。
6. **06 二輪八題進階成品試玩台**：透過題號切換器（01–08）與子視角按鈕，現場操作藍鵲動畫、石虎遊戲、3D 街角、極光 Shader 與設計稿像素差異圖。
7. **07 三輪 17 題綜合選型指南**：整合三輪實測（含 Orchestrator vs 單代理、Context 容量觀察）給出團隊日常分工建議表與原始成品入口。

### 狀態機（State Matrix）
| 狀態 ID | 觸發條件 | 主舞台可見內容 | 隱藏內容（Disclosure） | 離開條件 |
| :--- | :--- | :--- | :--- | :--- |
| `slide-view` | 初始載入、按 `←`/`→` 或點選頂部章節 `tab` | 當前唯一 `aria-selected="true"` 之簡報章節 `tabpanel` | 其餘 5 個章節（`hidden` + `data-state="closed"`）及燈箱 | 切換其他章節或開啟燈箱 |
| `arena-task` | 在第 5 章節點選題號 `01`–`08` 或子視角按鈕 | 當前選中單一題號之三家並排預覽、關鍵驗收數據與試玩鈕 | 其餘 7 題成品與次要驗證圖 | 點選其他題號或翻頁 |
| `modal-loupe` | 點擊任一桌面截圖或成品預覽圖 | 全螢幕高解析原圖、圖說、同組三家快速切換籤 | 鎖定背景捲動與簡報翻頁鍵 | 按 `Esc` 或關閉鈕 |
| `modal-live` | 點擊「現場試玩／開啟互動成品」 | 內嵌 `iframe` 執行 SVG 動畫／石虎遊戲／3D 檢視器／極光 Shader，頂部附三家即時切換鈕 | 暫停主舞台方向鍵翻頁（避免干擾遊戲方向鍵操作） | 按 `Esc` 或關閉鈕 |

## 3. 資訊優先序、首屏盤點與延後揭露（Phase 4）
- **`primary_question`**：面對更貼近真實工程與物理約束的第二輪進階題，這三個 AI 桌面整合介面在「過程掌控、完賽驗收、以及標準答案實測表現」上各有什麼差異？
- **`first_viewport_answer`**：首屏直接給出二輪升級規則（8 題分 A/B 兩組＋隱藏答案對帳）與三家高推理設定下的完賽時間與介面特色摘要，主講人一開頁即可開講或一鍵跳入任一章節／考題。

### First-Viewport Inventory（首屏保留與移出清單）
- **`kept_in_first_viewport`（`must-see-now`）**：
  1. 頂部極簡章節導覽列（`role="tablist"`，6 個章節籤＋第一輪連結＋離線 PPTX＋全螢幕鈕）。
  2. 當前章節唯一主舞台（封面左欄破題與 8 題快跳鈕＋右欄三家二輪設定與完賽表現對照）。
  3. 底部簡報頁碼進度與唯一主 CTA（`下一頁 →`）。
- **`intentionally_deferred_items`**：
  - **第 2～6 章節簡報內容**（`next-step-only`）：`hidden_now_because` 一次塞入會造成垂直捲動與資訊過載；`reveal_trigger` 點擊頂部章節籤、底部上下頁或按鍵盤 `←`/`→`；`container` `<section role="tabpanel" hidden>`。
  - **其餘 7 道考題的三家並排圖卡與裁判差異圖**（`on-demand-reference`）：`hidden_now_because` 避免 24 張成品圖形成卡片農場；`reveal_trigger` 於第 5 章節點擊題號膠囊或子視角按鈕；`container` `#arena-trio-grid`。
  - **高解析 UI 截圖放大與遊戲／3D／Shader 互動實機畫面**（`on-demand-reference`）：`hidden_now_because` 保護簡報閱讀節奏並避免背景同時跑 3 個 WebGL 消耗 GPU；`reveal_trigger` 點擊截圖或「▶ 現場試玩」按鈕；`container` `#media-modal[hidden]`。
  - **檔案載入異常或音訊啟動提示**（`error-only`）：`hidden_now_because` 正常瀏覽無須干擾；`reveal_trigger` 僅於試玩互動遊戲／3D 時在燈箱頂部顯示單行操作提醒；`container` `#modal-hint`。

### 資訊架構表（Information Architecture Table）
| 資訊項目 | 區塊角色 (Role) | 使用頻率 | 首屏必須 | 所屬狀態 | 顯示條件 | 容器控制項 | 可收合 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 章節導覽與投影工具列 | `action-critical` | 高 | 是 | 全程 | 常駐單行 52px | `<header>` + `tablist` | 否 |
| 當前簡報主舞台 | `action-critical` | 高 | 是 | `slide-view` | 僅當前選中章節顯示 | `<main class="workbench">` + `tabpanel` | 其餘 `hidden` |
| 8 題同台切換與子視角列 | `decision-supporting` | 中高 | 否 | `arena-task` | 進入第 5 章節時 | Segmented pills | 按題切換 |
| 實機 Demo 與高解析放大燈箱 | `reference` | 中 | 否 | `modal-*` | 點擊圖片或試玩鈕時 | Modal dialog (`hidden`) | 是（`Esc`） |
| 簡報進度與上下頁控制列 | `status-feedback` | 高 | 是 | 全程 | 常駐單行 46px | `<footer>` | 否 |
