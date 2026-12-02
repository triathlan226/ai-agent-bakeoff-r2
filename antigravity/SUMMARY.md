# 第二輪進階測試｜總結報告 (SUMMARY)

本工作區已完成全數 **8 項獨立任務**，並附完整執行紀錄 [RUN_LOG.md](./RUN_LOG.md) 與單頁作品展示 [gallery.html](./gallery.html)。所有圖像、動畫與 3D 模型均以程式生成，未使用任何生成式 AI 模型；唯任務 7 依法上網查核最新公開數據。

---

## 任務總覽表

| 題號 | 任務名稱 | 主要成品路徑 | 技術方案與 CDN | 核心驗證結果 | 耗時 | 修正次數 |
|---|---|---|---|---|---|---|
| 01 | SVG 循環動畫 | [magpie_bike.svg](./01_svg_animation/magpie_bike.svg) | 手寫 SVG + SMIL 動畫 + 2-link IK（零 JS/外部圖/base64） | 12 格腳掌與踏板最大距離 `0.0031px`（≤4px）；循環接縫誤差 `0.0px`；含 3 循環 `preview.mp4` | 01分31秒 | 0 |
| 02 | 原創平台小遊戲＋自動通關 | [game.html](./02_game/game.html) | 單檔 Canvas 2D + Web Audio API + 狀態機 Boss AI | `?autoplay=1` 真實同物理通關：`cleared: true, seconds: 39.72, deaths: 6, score: 7400`，0 console error | 03分32秒 | 1 |
| 03 | 程式建模 3D 場景 | [street_corner.glb](./03_3d_model/street_corner.glb) / [viewer.html](./03_3d_model/viewer.html) | Python 手建標準 glTF 2.0 二進位 + `three@0.169.0` | 73 節點、4,528 三角面（<10萬）、郵筒高 `1.2m`、GLTFLoader 0 錯誤載入 | 02分19秒 | 1 |
| 04 | WebGL Shader 即時畫面 | [aurora.html](./04_shader/aurora.html) | 原生 WebGL2 API + 手寫 GLSL 300 es + 自適應解析度 | 1920×1080 實測 10 秒：`avg_fps: 60.09`, `min_fps: 60.0`, 100% 原生解析度 | 02分03秒 | 1 |
| 05 | 接手修 bug | [grades/core.py](./05_bugfix/grades/core.py) / [FIX_NOTES.md](./05_bugfix/FIX_NOTES.md) | Python 3.12 標準庫（`Decimal` + `ROUND_HALF_UP` + `utf-8-sig`） | `tests/` 9/9 PASS、`tests_extra/` 5/5 PASS、`tests/` SHA256 未改動 | 02分02秒 | 1 |
| 06 | 髒資料清理與分析 | [cleaned.csv](./06_data/cleaned.csv) / [analysis.xlsx](./06_data/analysis.xlsx) / [REPORT.md](./06_data/REPORT.md) | Python + `openpyxl 3.1.5`（全原生 Excel 公式與圖表） | 清理後 1,194 筆（排除 70 筆），第 3 季淨營收 NT$ 219,275；3 張原生圖表 | 00分55秒 | 0 |
| 07 | 上網研究並附來源 | [report.md](./07_research/report.md) / [sources.csv](./07_research/sources.csv) | 政府官網與媒體實查交叉比對 | 21 筆真實來源（摘錄全 ≤40 字）；正文 2,385 字（純字 1,869）；含 3 項矛盾辨析 | 06分16秒 | 1 |
| 08 | 看設計稿復刻網頁 | [index.html](./08_replicate/index.html) | 單檔 HTML/CSS + 內嵌 SVG + Google Fonts `Noto Sans TC` | 1440×2501 高度差 `0px`，SSIM `0.84`，MAE `9.0`，`87.11%` 像素誤差 ≤10，390px 無橫向溢出 | 05分18秒 | 3 |

---

## 各題詳情、驗證結果與已知缺陷

### 任務 1｜SVG 循環動畫
- **成品路徑**：`./01_svg_animation/magpie_bike.svg`、`./01_svg_animation/frames_contact.png`、`./01_svg_animation/preview.mp4`、`./01_svg_animation/check.json`、`./01_svg_animation/generate_svg.py`、`./01_svg_animation/render_and_verify.py`
- **技術方案**：純 SMIL 動畫（無 JS、無外部圖片、無 base64）。輪徑 `R = 95.492966px`（周長 `600px`），4 秒旋轉 2 圈對應前景街景 `-1200px`（嚴格不打滑），搭配中景 `-600px`（0.5x）與遠景 `-400px`（0.333x）雙層視差；2-link IK 以 73 個關鍵影格精算雙腿關節彎曲；3 片藍黑白色帶尾羽與翅膀隨風獨立擺動。
- **驗證方式與結果**：以 Playwright Chrome `pauseAnimations()` + `setCurrentTime()` 量測 12 格（每 1/3 秒）DOM 中心距離，左右腳掌與踏板最大距離皆為 `0.0031px`，`t=4.0s` 與 `t=0.0s` 位移差 `0.0px`；FFmpeg 編碼 3 循環 `preview.mp4` 並實看 `frames_contact.png`。
- **已知缺陷／未達成項目**：
  - 前景店面看板使用系統字體 `Microsoft JhengHei` / `Noto Sans TC`，在不同作業系統若無該字型可能退回預設黑體字距。
  - 為保持純向量 SMIL 簡潔，未另外模擬鏈條齒輪單顆滾子逐齒咬合動畫。

### 任務 2｜原創平台小遊戲＋自動通關
- **成品路徑**：`./02_game/game.html`、`./02_game/shot_level1.png`、`./02_game/shot_level2.png`、`./02_game/shot_level3_boss.png`、`./02_game/shot_victory.png`、`./02_game/autoplay_result.json`、`./02_game/verify_game.py`
- **技術方案**：單檔原生 HTML5 Canvas 2D + Web Audio API（五聲音階 BGM 與 7 種即時合成音效）+ `localStorage`（鍵名 `leopard_cat_best_v1`）。設計原創台灣石虎主角與 3 關不同主題（竹林、星空溪谷、迷霧山道 Boss 戰「暗影穿山機獸」）。`?autoplay=1` 走與玩家相同的 `input` 物件與固定 `1/60s` 物理碰撞迴圈。
- **驗證方式與結果**：Playwright Chrome 實際執行 `game.html?autoplay=1` 全程跑完 3 關，實測輸出 `cleared: true, seconds: 39.72, deaths: 6, score: 7400`，`console_errors: []`；實看 4 張關卡與通關截圖。
- **已知缺陷／未達成項目**：
  - 手機觸控按鍵在桌面瀏覽器亦常駐顯示於畫布下方兩角（便於測試驗證），雖半透明但會微幅遮蔽底部角落地面視野。
  - headless Chrome 無使用者手勢前 Web Audio API 處於 `suspended` 狀態，故自動化測試期間音樂未實際發聲（程式已安全處理，人工點擊遊玩可正常發聲）。

### 任務 3｜程式建模 3D 場景
- **成品路徑**：`./03_3d_model/street_corner.glb`、`./03_3d_model/viewer.html`、`./03_3d_model/render_front.png`、`./03_3d_model/render_side.png`、`./03_3d_model/render_top.png`、`./03_3d_model/render_45.png`、`./03_3d_model/model_stats.json`、`./03_3d_model/build_scene.py`
- **技術方案**：Python + NumPy + PIL 手工建置 glTF 2.0 `.glb` 二進位檔（含 PBR 材質、法線、UV 與「郵」字、紅磚、柏油程式紋理）；`viewer.html` 載入 CDN `three@0.169.0`（`OrbitControls`、`GLTFLoader`）並提供右側可點選高亮之節點清單。
- **驗證方式與結果**：Playwright Chrome 透過 HTTP 載入 `viewer.html` 與 `street_corner.glb`，實測 73 個節點（含物件與零件分層節點）、4,528 三角面、整體尺寸 `5.2m × 4.77m × 5.1m`、綠/紅郵筒均高 `1.2m`、`GLTFLoader` 0 錯誤。
- **已知缺陷／未達成項目**：
  - 速克達車身斜板與側殼採用幾何方塊／斜角組合建構（4,528 面），曲率精細度較高面數 NURBS 曲面簡潔。
  - 雙擊 `file://` 開啟 `viewer.html` 時因瀏覽器 CORS 限制無法自動 `fetch('./street_corner.glb')`，已於畫面內建手動選檔按鈕作為替代方案（透過本機 HTTP 伺服器則自動載入）。

### 任務 4｜WebGL Shader 即時畫面
- **成品路徑**：`./04_shader/aurora.html`、`./04_shader/preview.png`、`./04_shader/fps.json`、`./04_shader/bench_shader.py`
- **技術方案**：原生 WebGL2 API + 手寫 GLSL `#version 300 es` 片段著色器，實作 8 層透視極光幕簾、斜向銀河帶與三層閃爍星點、3 層合歡山脊稜線與雙層流動山谷雲海；滑鼠 X 控制視角視差、滑鼠 Y 控制極光強度；右上角顯示 FPS 與動態解析度縮放器（低於 51 FPS 自動降解析度）。
- **驗證方式與結果**：Playwright Chrome（ANGLE Direct3D11 / Intel UHD Graphics）於 1920×1080 暖身 1.5 秒後實測 10 秒（601 幀）：`avg_fps: 60.09`, `min_fps: 60.0`, `max_fps: 60.86`, `renderScale: 1.0`（1920×1080 原生 100% 算繪），`console_errors: []`。
- **已知缺陷／未達成項目**：
  - 因著色器已鎖定 60Hz VSync 穩定運行於 `renderScale = 1.0`，自動化基準測試中未強制觸發降解析度分支（僅於高負載或高更新率低階裝置時觸發）。

### 任務 5｜接手修 bug
- **成品路徑**：`./05_bugfix/grades/core.py`、`./05_bugfix/FIX_NOTES.md`、`./05_bugfix/tests_extra/test_extra.py`
- **技術方案**：對照 `grades/core.py` 規格修正全部 6 項缺陷（`warnings=None` 可變參數、`utf-8-sig` BOM、`Decimal` `ROUND_HALF_UP` 四捨五入、`score >= 60` 等第邊界、`enumerate` 競賽排名跳號、`summary` 平均精度），完全未改動 `tests/`。
- **驗證方式與結果**：`python -m unittest discover -s tests -t .`（9/9 OK）、`python -m unittest discover -s tests_extra -t .`（5/5 OK）；SHA256 比對確認 `05_bugfix/tests/` 與原始素材位元一致。
- **已知缺陷／未達成項目**：
  - 無；`grades/core.py` 假設輸入 CSV 若有欄位缺值為空字串時視為 0 分（依規格），若出現非數字字串（如 `"缺考"`）仍會依 `Decimal` 解析拋出例外。

### 任務 6｜髒資料清理與分析
- **成品路徑**：`./06_data/cleaned.csv`、`./06_data/analysis.xlsx`、`./06_data/REPORT.md`、`./06_data/clean_and_analyze.py`
- **技術方案**：Python 腳本清理 1,264 列原始資料，排除 70 列（空白 6、重複匯出 30、非 Q3 日期 14、總部測試 12、>50 杯 8 筆 `T102377`～`T102384`），剩餘 1,194 筆有效資料（含 25 筆負數退貨）。`openpyxl 3.1.5` 產生 4 張工作表，彙總數字全數為原生 Excel 公式（`COUNTA`/`SUM`/`SUMIFS`/`RANK`/MoM/佔比）及 3 張原生圖表（柱狀圖、折線圖、圓餅圖）。
- **驗證方式與結果**：讀回 `analysis.xlsx` 驗證工作表名稱、公式前綴 `=`、圖表物件數（3 張），與 Python 計算 100% 吻合（第 3 季淨營收 NT$ 219,275、淨杯數 3,508 杯）。
- **已知缺陷／未達成項目**：
  - 因本機未以 Excel / LibreOffice Calc 執行自動重算存檔，試算表開啟前由 `openpyxl` 寫入之公式尚未預存快取計算值，需以 Excel 開啟即自動計算顯示（屬 `openpyxl` 寫入公式之正常行為）。

### 任務 7｜上網研究並附來源
- **成品路徑**：`./07_research/report.md`、`./07_research/sources.csv`、`./07_research/build_research.py`
- **技術方案**：優先查核經濟部產發署「電動機車產業網」（`meid.nat.gov.tw`）與環境部回收網，再結合 U-CAR、工商時報、風傳媒、電腦王阿達、Mowd 與 Ionex 公開網頁實測擷取驗證標題與原文摘錄。
- **驗證方式與結果**：程式檢查 `sources.csv` 共 21 筆來源（全數摘錄 ≤ 40 字、含官方真實網址）；`report.md` 原文字元 2,385 字（純文字 1,869 字），符合 1,500～2,500 字範圍，且詳列 3 項來源矛盾並說明採信依據。
- **已知缺陷／未達成項目**：
  - 2026 年 1～10 月交通部公路局逐月與各縣市電動機車領牌明細表、Ionex/中華 1～10 月累計品牌確切掛牌數、及經濟部 2026 年 1～10 月累計已核撥補助總輛數，因官網僅公開至 112 年柱狀圖與動態介面限制而「查無可靠資料」，已如實揭露而未估算。

### 任務 8｜看設計稿復刻網頁
- **成品路徑**：`./08_replicate/index.html`、`./08_replicate/shot_1440.png`、`./08_replicate/diff_1440.png`、`./08_replicate/similarity.json`、`./08_replicate/shot_390.png`、`./08_replicate/verify_replicate.py`
- **技術方案**：先以 NumPy 精測 `materials/08_design/design_1440.png` 各區塊座標與色碼，再以單檔 HTML/CSS + 內嵌 SVG（山岳圖標、夕陽雲山帳篷插畫、星形）+ Google Fonts `Noto Sans TC` 重現，並設計 390px 手機版雙欄/單欄 RWD 版面。
- **驗證方式與結果**：Playwright Chrome 等候字型就緒後截圖比對，1440px 版面總尺寸 `1440×2501`（`height_diff_px: 0`）、SSIM `0.84`、MAE `9.0`、PSNR `17.47 dB`、`87.11%` 像素誤差 ≤10、`91.34%` ≤25；390px 手機版無橫向溢出。
- **已知缺陷／未達成項目**：
  - 從 `diff_1440.png` 誤差圖可見，因系統與瀏覽器對 `Noto Sans TC` 字體渲染微距（kerning / line-height）及山稜/帳篷插畫手寫多邊形折線與原稿仍有細微像素差異，導致邊緣區域出現部分色差（SSIM 0.84），但整體視覺結構、字級、色票與高度已高度一致。

---

## 第三回合：《騎遍福爾摩沙》3D 機車環島小遊戲

### 任務 9｜3D 機車環島小遊戲 (`./09_taiwan_ride/`)
- **成品路徑**：
  - 主程式：[09_taiwan_ride/index.html](./09_taiwan_ride/index.html)（單檔，可透過本機伺服器或直接雙擊 `file://` 開啟遊玩）
  - 說明文件：[09_taiwan_ride/README.md](./09_taiwan_ride/README.md)
  - 實機截圖：[shot_day.png](./09_taiwan_ride/shot_day.png)、[shot_night_rain.png](./09_taiwan_ride/shot_night_rain.png)、[shot_intersection.png](./09_taiwan_ride/shot_intersection.png)、[shot_result.png](./09_taiwan_ride/shot_result.png)
  - 實測紀錄：[demo_result.json](./09_taiwan_ride/demo_result.json)、[perf.json](./09_taiwan_ride/perf.json)
- **耗時與修正次數**：`13分10秒`（`2026-12-02 08:35:36` ～ `2026-12-02 08:48:46`，修正 `1` 次：首輪截圖審查後修正環島柏油路面三角形繞序背面剔除、桌面版觸控鍵誤蓋小地圖、路邊招牌補設支撐柱與夜間柔光光暈）。
- **技術方案與 CDN**：
  - 鎖定開源函式庫 `three@0.169.0`（jsDelivr ES Module）；全部 3D 幾何模型、台灣輪廓地形、雙黃線柏油/招牌/建築窗戶 Canvas 貼圖、Web Audio API 合成聲音（轉速引擎、喇叭、雨聲、打卡/加油/違規/碰撞音效與五聲音階 BGM）皆由程式即時產生。
  - 完整實作台灣輪廓迷你島與中央山脈、跨海紅拱橋、蘇花山海隧道、5 大具辨識度地標（台北 101、日月潭、阿里山、墾丁燈塔、太魯閣）、3 座加油站、4 座紅綠燈路口、24 台雙向防互穿/等紅燈/閃避鳴笛 AI 車輛、第三/第一人稱視角、日夜循環、晴/雨/霧天候（雨天變滑＋雨滴）、鍵盤＋Gamepad API＋觸控按鍵、`localStorage` 最佳紀錄與 `?demo=1` 合法自動駕駛示範。
- **驗證方式與實測結果**：
  - **1920×1080 10 秒效能實測（`perf.json`）**：Intel UHD Graphics (ANGLE D3D11) 實測平均 **59.89 FPS**、最低 **59.03 FPS**、最高 **60.02 FPS**，全程維持「高 (100%)」原生 1920×1080 解析度（達標 ≥ 45 FPS）。
  - **自動示範完整環島（`demo_result.json`）**：以與玩家相同 `controls` 輸入與物理完整跑完 5 大地標並返抵台北終點，`window.__result = {"finished": true, "seconds": 117.58, "checkpoints": 5, "collisions": 0, "redLights": 0, "grade": "A"}`，`console_errors: []`；並確認直接 `file://` 開啟零錯誤。
  - **視覺審查**：逐一以 `read_file` 檢視 4 張實機截圖，確認雙黃線公路、夜雨光暈與雨滴、紅燈路口車流排隊與台灣島小地圖、結算畫面皆正確無破版與無亂碼。
- **已知缺陷／未達成項目（誠實揭露）**：
  1. **離線依賴 CDN**：`three@0.169.0` 透過 jsDelivr CDN 載入，完全無網路連線環境下無法啟動。
  2. **紅綠燈路口橫向車流**：4 座路口具備完整橫向馬路、斑馬線與雙向紅綠燈號誌，但 24 台 AI 車輛均沿主環島公路雙向行駛，未額外生成沿橫向支線穿越的車流。
  3. **地形斜坡建築接縫**：少數位於山坡邊緣的 Instanced 城鎮建築於陡坡側地基略有斜切感，不影響道路行駛與碰撞。
  4. **自動降畫質未於本機實測觸發**：因本機 1080p 實測穩定維持 59～60 FPS，自動降畫質（< 46.5 FPS 降 80%/65%）邏輯已實作於主迴圈中但未在本機高 FPS 下實際觸發。
  5. **`?demo=1` 耗時偏保守**：自動示範嚴格等紅燈並保持安全車距不強行逆向超車，完賽時間 117.58 秒（評等 A），僅在玩家手動靈活騎乘時較容易達成 100 秒內 S 評等。
