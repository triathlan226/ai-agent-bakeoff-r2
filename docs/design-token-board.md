# Design Token Board — 三大 AI 桌面整合介面二輪進階實測簡報舞台

## 1. 視覺方向與純度聲明（Direction Purity）
- **採用方向**：**Warm Editorial Briefing Stage（暖白編輯簡報舞台）**——延續第一輪高辨識度的會議室 16:9 投影美學，採用溫潤米白畫布（避免全白刺眼與純黑反光）、高對比墨黑標題，以及三家產品固定語意色標（Codex 森林青、Antigravity 皇家靛藍、Claude 琥珀赤陶），讓真實桌面 UI 截圖與 8 道進階題互動成品成為唯一視覺重心。
- **明確不採用（Anti-Slop Guardrails）**：
  - 不採用紫藍霓虹漸層、發光邊框或深色科幻模板。
  - 不採用將 8 題 × 3 家＝24 張卡片一次往下堆疊的卡片農場（Card Farm）。
  - 不採用巨幅口號 Hero 擠壓實機對照舞台，亦不混入後台管理側欄（Admin Rail）。

## 2. Semantic Color Tokens
| Token | Value | 用途與語意 |
| :--- | :--- | :--- |
| `--bg-canvas` | `#F4F1EA` | 16:9 投影舞台外框與柔和暖灰米底 |
| `--bg-stage` | `#FFFDF9` | 主簡報舞台表面（Primary Stage Surface） |
| `--bg-subtle` | `#ECE7DC` | 分段切換器、表頭與次級資訊底色 |
| `--bg-ink` | `#15181E` | 全螢幕實機試玩燈箱與高對比主按鈕底色 |
| `--text-primary` | `#15181E` | 主標題與核心結論文字（對比度 > 14:1） |
| `--text-secondary` | `#464C56` | 輔助說明、表格與觀察重點（對比度 > 7:1） |
| `--text-muted` | `#68707D` | 頁碼、時間戳與快捷鍵提示（對比度 > 4.6:1） |
| `--border-hairline` | `#DCD5C7` | 細分隔線與容器邊界 |
| `--border-strong` | `#B5AC9B` | 互動元件懸停與選取邊框 |
| `--brand-codex` | `#0F766E` | OpenAI ChatGPT Codex（`GPT-6.2 Sol 高`）語意色 |
| `--brand-codex-soft` | `#E5F4F1` | Codex 標籤與數據強調底色 |
| `--brand-agy` | `#1D4ED8` | Google Antigravity（`Neon + Hydrogen High`）語意色 |
| `--brand-agy-soft` | `#E8EFFD` | Antigravity 標籤與數據強調底色 |
| `--brand-claude` | `#B45309` | Anthropic Claude Desktop（`Opus 5.5 高`）語意色 |
| `--brand-claude-soft` | `#FEF3E2` | Claude 標籤與數據強調底色 |
| `--status-pass` | `#15803D` | 隱藏測試與標準答案全數通過標記 |
| `--status-warn` | `#B45309` | 視覺微瑕或需人工留意項目 |
| `--accent-primary` | `#15181E` | 唯一主行動按鈕（下一頁 / 啟動現場試玩） |
| `--focus-ring` | `#1D4ED8` | 鍵盤無障礙 `:focus-visible` 2px 外框 |

## 3. Typography Tokens
- **Display / Slide Title (`--font-display`)**：`"Noto Serif TC", "PMingLiU", serif` — 建立專業簡報的章節張力與閱讀錨點。
- **UI & Body (`--font-sans`)**：`"Noto Sans TC", "Microsoft JhengHei", system-ui, sans-serif` — 確保 16:9 投影幕中後排同事清晰易讀。
- **Data & Metrics (`--font-mono`)**：`"JetBrains Mono", "Cascadia Mono", Consolas, monospace` — 用於耗時（`41m 12s`）、像素差異率（`0.05%`）、FPS 與營收金額，強制啟用 `font-variant-numeric: tabular-nums`。

| Scale Token | Fluid Size | Weight / Line-Height | 用途 |
| :--- | :--- | :--- | :--- |
| `--text-hero` | `clamp(1.9rem, 3.1vw, 3.05rem)` | `900 / 1.16` | 封面主標題 |
| `--text-slide-title` | `clamp(1.3rem, 1.95vw, 1.92rem)` | `800 / 1.24` | 各頁簡報核心命題標題 |
| `--text-section` | `clamp(1rem, 1.18vw, 1.18rem)` | `700 / 1.35` | 三家欄位標題與任務名 |
| `--text-body` | `clamp(0.88rem, 0.98vw, 0.98rem)` | `400 / 1.52` | 簡報條列重點與表格內文 |
| `--text-caption` | `clamp(0.76rem, 0.84vw, 0.86rem)` | `500 / 1.4` | 圖說、膠囊標籤與快捷鍵提示 |

## 4. Spatial, Viewport Budget & Motion Tokens
- **16:9 Viewport Budget**：桌面寬螢幕（`>= 1024px`）鎖定 `100dvh` 單畫面簡報舞台（頂部導覽列 `52px` ＋ 中央主舞台 `> 83%` 可視高度 ＋ 底部簡報控制列 `46px`），確保主舞台完整落在首屏且零垂直溢出；窄視窗與手機（`< 1024px`）自動解除高度鎖定，轉為單欄流式閱讀並保持零橫向捲動。
- **Spacing Scale**：`--space-1: 4px`, `--space-2: 8px`, `--space-3: 12px`, `--space-4: 16px`, `--space-5: 22px`, `--space-6: 30px`。
- **Radius**：`--radius-sm: 8px`, `--radius-md: 12px`, `--radius-lg: 18px`, `--radius-pill: 999px`。
- **Elevation**：`--shadow-stage: 0 10px 32px rgba(21, 24, 30, 0.06)`、`--shadow-modal: 0 24px 64px rgba(0, 0, 0, 0.45)`。
- **Motion**：`--ease-out: cubic-bezier(0.22, 1, 0.36, 1)`，切換過渡 `160ms`；完整支援 `@media (prefers-reduced-motion: reduce)`。
