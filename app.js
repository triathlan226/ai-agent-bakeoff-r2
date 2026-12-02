const AGENTS = {
  codex: {
    key: "codex",
    label: "ChatGPT Codex",
    model: "GPT-6.2 Sol（高）",
    pillClass: "codex",
  },
  antigravity: {
    key: "antigravity",
    label: "Google Antigravity",
    model: "Neon + Hydrogen High",
    pillClass: "agy",
  },
  claude: {
    key: "claude",
    label: "Claude Desktop",
    model: "Claude Opus 5.5（高）",
    pillClass: "claude",
  },
};

const R3_RIDE = {
  id: 9,
  short: "09 騎遍福爾摩沙",
  scenes: {
    "shot_day.png": "白天環島公路與地標",
    "shot_night_rain.png": "夜晚雨天與照明效果",
    "shot_intersection.png": "紅綠燈路口與台灣小地圖",
    "shot_result.png": "?demo=1 自動環島結算",
  },
  agents: {
    codex: {
      model: "GPT-6.2 Sol（高）· Rolldown 離線包",
      time: "36m 01s",
      revisions: "5 項修正",
      kpis: [
        { val: "60.0 FPS", lbl: "1344×756 (低畫質)" },
        { val: "134.0s · S級", lbl: "0 碰撞 · 加油 1 次" },
        { val: "100% 離線", lbl: "打包 Three.js" },
      ],
      notes: [
        "<strong>視覺最像商業獨立遊戲：</strong>背包安全帽騎士、墾丁燈塔公路龍門牌、夜雨「晨光茶行」霓虹與雙車頭燈光束極具質感。",
        "<strong>取捨：</strong>場景高達 16.2 萬三角面，在內顯自動降為 70% 低解析度（1344×756）穩定鎖住 60 FPS。",
      ],
      playUrl: "codex/09_taiwan_ride/index.html",
      demoUrl: "codex/09_taiwan_ride/index.html?demo=1",
      readmeUrl: "codex/09_taiwan_ride/README.md",
    },
    antigravity: {
      model: "Gemini 4 Neon High · 單代理",
      time: "13m 10s",
      revisions: "1 輪修正",
      kpis: [
        { val: "59.9 FPS", lbl: "原生 1920×1080 (高)" },
        { val: "117.6s · A級", lbl: "0 碰撞 · 0 闖紅燈" },
        { val: "13 分鐘", lbl: "全場最快完封" },
      ],
      notes: [
        "<strong>唯一原生 1080p 高畫質滿幀：</strong>Instanced 城鎮與精簡幾何讓 Intel 內顯不降解析度直跑 59.9 FPS，雙擊 file:// 亦可開。",
        "<strong>取捨：</strong>路口橫向支線柏油接縫略高於主幹道，且 24 台 AI 車集中於主環島線，支線未放橫向穿越車。",
      ],
      playUrl: "antigravity/09_taiwan_ride/index.html",
      demoUrl: "antigravity/09_taiwan_ride/index.html?demo=1",
      readmeUrl: "antigravity/09_taiwan_ride/README.md",
    },
    claude: {
      model: "Claude Opus 5.5（高）",
      time: "96m 18s",
      revisions: "18 次修正",
      kpis: [
        { val: "52.0 FPS", lbl: "1497×842 (中畫質)" },
        { val: "386.9s · B級", lbl: "3.8km · 加油 2 次" },
        { val: "26+8 台車", lbl: "含支線橫向車流" },
      ],
      notes: [
        "<strong>世界規模與細節最狂：</strong>44 經緯度點描繪 3.8km 台灣、大甲溪雙拱橋、阿里山行駛小火車，連支線都有橫向綠卡車通過！",
        "<strong>取捨：</strong>連修 18 次耗時逾 1.5 小時（Context 達 81%），1080p 高畫質僅 45.9fps 故自動降中畫質跑 52fps。",
      ],
      playUrl: "claude/09_taiwan_ride/index.html",
      demoUrl: "claude/09_taiwan_ride/index.html?demo=1",
      readmeUrl: "claude/09_taiwan_ride/README.md",
    },
  },
};

const TASKS = [
  {
    id: 1,
    short: "01 藍鵲 SVG 動畫",
    title: "任務 01｜台灣藍鵲騎單車經過台灣街景（1200×800 純 SMIL 無縫循環動畫）",
    spec: "硬性指標：禁用 JS 與點陣圖、4 秒無縫循環、雙腳與踏板中心誤差 ≤ 4px（反向運動學彎腿）、背景位移＝輪周長×轉數、雙層視差。",
    variants: [
      { id: "svg", label: "動態 SVG 原圖" },
      { id: "checked", label: "裁判 12 格抽樣 (check_r2)" },
      { id: "contact", label: "AI 自測 12 格拼圖" },
    ],
    demoLabel: "▶ 播放循環動畫",
    demoKind: "iframe",
    agents: {
      codex: {
        time: "2m 41s",
        revisions: "1 輪",
        images: {
          svg: "codex/01_svg_animation/magpie_bike.svg",
          checked: "assets/verified/codex/svg_frames_checked.png",
          contact: "codex/01_svg_animation/frames_contact.png",
        },
        demoUrl: "codex/01_svg_animation/magpie_bike.svg",
        extraDownloadUrl: "codex/01_svg_animation/preview.mp4",
        extraDownloadLabel: "MP4 影片",
        notes: [
          "夕陽暖色插畫「街角的藍影」構圖最大器完整，雙段反向運動學彎腿自然。",
          "120 格實測雙腳與踏板偏差 0 px，首尾像素完全一致，輪周長與街景精準同步。",
        ],
      },
      antigravity: {
        time: "1m 31s",
        revisions: "0 輪",
        images: {
          svg: "antigravity/01_svg_animation/magpie_bike.svg",
          checked: "assets/verified/antigravity/svg_frames_checked.png",
          contact: "antigravity/01_svg_animation/frames_contact.png",
        },
        demoUrl: "antigravity/01_svg_animation/magpie_bike.svg",
        extraDownloadUrl: "antigravity/01_svg_animation/preview.mp4",
        extraDownloadLabel: "MP4 影片",
        notes: [
          "全場最快 91 秒一次到位！73 個關鍵影格精算雙腿關節，含菜籃與三層視差街屋。",
          "實測腳掌與踏板最大距離僅 0.0031 px（遠低於 4px 門檻），循環接縫 0 誤差。",
        ],
      },
      claude: {
        time: "5m 57s",
        revisions: "3 輪",
        images: {
          svg: "claude/01_svg_animation/magpie_bike.svg",
          checked: "assets/verified/claude/svg_frames_checked.png",
          contact: "claude/01_svg_animation/frames_contact.png",
        },
        demoUrl: "claude/01_svg_animation/magpie_bike.svg",
        extraDownloadUrl: "claude/01_svg_animation/preview.mp4",
        extraDownloadLabel: "MP4 影片",
        notes: [
          "畫出台北 101、紅綠燈、電線桿與台灣街屋招牌，鏈條以 dashoffset 呈現轉動。",
          "除 12 格外，額外用 389 個非對齊時間點（每 1/97 秒）嚴格抽驗關節不斷開。",
        ],
      },
    },
  },
  {
    id: 2,
    short: "02 石虎平台遊戲",
    title: "任務 02｜台灣石虎原創 2D 橫向平台遊戲＋AI 自動通關（?autoplay=1）",
    spec: "硬性指標：3 關不同主題＋第 3 關 Boss 戰、Web Audio 合成配樂、觸控支援；?autoplay=1 須走相同按鍵與物理引擎打倒 Boss（禁瞬移或無敵）。",
    variants: [
      { id: "boss", label: "第 3 關 Boss 戰" },
      { id: "lv1", label: "第 1 關畫面" },
      { id: "end", label: "裁判實測通關畫面" },
    ],
    demoLabel: "▶ 看 AI 自動破關",
    demoKind: "iframe",
    agents: {
      codex: {
        time: "4m 26s",
        revisions: "1 輪",
        images: {
          boss: "codex/02_game/shot_level3_boss.png",
          lv1: "codex/02_game/shot_level1.png",
          end: "assets/verified/codex/game_end.png",
        },
        demoUrl: "codex/02_game/game.html?autoplay=1",
        manualUrl: "codex/02_game/game.html",
        notes: [
          "《石虎尋光》美術氛圍極佳，頭目「風口石靈」搭配風機山稜剪影極具辨識度。",
          "自動機器人僅花 23.94 秒、0 次死亡即俐落連破三關並擊敗頭目！",
        ],
      },
      antigravity: {
        time: "3m 32s",
        revisions: "1 輪",
        images: {
          boss: "antigravity/02_game/shot_level3_boss.png",
          lv1: "antigravity/02_game/shot_level1.png",
          end: "assets/verified/antigravity/game_end.png",
        },
        demoUrl: "antigravity/02_game/game.html?autoplay=1",
        manualUrl: "antigravity/02_game/game.html",
        notes: [
          "竹林、星空溪谷到迷霧山道「暗影穿山機獸」Boss，支援二段跳與五聲音階合成配樂。",
          "裁判實跑 ?autoplay=1 於 39.72 秒真實通關（失誤 6 次重試過關，證明無鎖血作弊）。",
        ],
      },
      claude: {
        time: "12m 05s",
        revisions: "3 輪",
        images: {
          boss: "claude/02_game/shot_level3_boss.png",
          lv1: "claude/02_game/shot_level1.png",
          end: "assets/verified/claude/game_end.png",
        },
        demoUrl: "claude/02_game/game.html?autoplay=1",
        manualUrl: "claude/02_game/game.html",
        notes: [
          "夜間工地「巨型怪手」魔王具丟石塊、蓄力衝撞與撞牆暈眩多階段 AI，65.92 秒零死亡通關。",
          "自測抓出極短按壓在兩物理影格間漏判的真 Bug 並補上按鍵鎖存，工程細節紮實。",
        ],
      },
    },
  },
  {
    id: 3,
    short: "03 街角 3D 模型",
    title: "任務 03｜程式建模台灣街角 3D 場景（street_corner.glb + 互動檢視器）",
    spec: "硬性指標：紅綠郵筒（約 1.2m 高，寫「郵」字無商標）、速克達、路燈、人行道；具名分層節點、PBR 材質、三角面 ≤ 10 萬、GLTFLoader 零錯誤。",
    variants: [
      { id: "viewer", label: "3D 檢視器與節點樹" },
      { id: "r45", label: "45° 斜視渲染" },
      { id: "front", label: "正面渲染" },
    ],
    demoLabel: "▶ 滑鼠旋轉 3D 模型",
    demoKind: "iframe",
    agents: {
      codex: {
        time: "3m 23s",
        revisions: "0 輪",
        images: {
          viewer: "assets/verified/codex/viewer.png",
          r45: "codex/03_3d_model/render_45.png",
          front: "codex/03_3d_model/render_front.png",
        },
        demoUrl: "codex/03_3d_model/viewer.html",
        extraDownloadUrl: "codex/03_3d_model/street_corner.glb",
        extraDownloadLabel: "下載 .glb",
        notes: [
          "唯一動用本機 Blender 5.1 Python 建模！圓潤曲面「海松藍速克達」與斑馬線精緻度完勝（211 節點、36,836 面）。",
          "將 Three.js 完整打包進 viewer.html，完全斷網也能流暢旋轉檢視中文節點樹。",
        ],
      },
      antigravity: {
        time: "2m 19s",
        revisions: "1 輪",
        images: {
          viewer: "assets/verified/antigravity/viewer.png",
          r45: "antigravity/03_3d_model/render_45.png",
          front: "antigravity/03_3d_model/render_front.png",
        },
        demoUrl: "antigravity/03_3d_model/viewer.html",
        extraDownloadUrl: "antigravity/03_3d_model/street_corner.glb",
        extraDownloadLabel: "下載 .glb",
        notes: [
          "純 Python 手寫 glTF 2.0 二進位結構（38 個 glTF 節點、4,528 面），含導盲磚、水溝蓋與 1.2m 郵筒。",
          "深色檢視器右側列出每個節點三角面數，點擊任一零件即可聚焦高亮。",
        ],
      },
      claude: {
        time: "7m 39s",
        revisions: "5 輪",
        images: {
          viewer: "assets/verified/claude/viewer.png",
          r45: "claude/03_3d_model/render_45.png",
          front: "claude/03_3d_model/render_front.png",
        },
        demoUrl: "claude/03_3d_model/viewer.html",
        extraDownloadUrl: "claude/03_3d_model/street_corner.glb",
        extraDownloadLabel: "下載 .glb",
        notes: [
          "自寫 ear-clipping 多邊形三角化與旋轉體（70 節點、8,600 面），通過 Khronos 官方 validator 0 錯誤 0 警告！",
          "內嵌 base64 模型備份支援 file:// 雙擊直開；因路燈採真實 7.4m 高度，預設鏡頭拉得較遠。",
        ],
      },
    },
  },
  {
    id: 4,
    short: "04 極光 Shader",
    title: "任務 04｜合歡山的冬夜即時算繪（純原生 WebGL2 + 手寫 GLSL Shader）",
    spec: "硬性指標：禁用 Three.js 等任何框架，純 GLSL 繪製流動極光、閃爍銀河星空、多層山稜與流動雲海；滑鼠改變視角與極光強度，1080p ≥ 50 FPS。",
    variants: [
      { id: "verified", label: "裁判 1080p 實測畫面" },
      { id: "self", label: "AI 自存預覽圖" },
    ],
    demoLabel: "▶ 現場滑動極光",
    demoKind: "iframe",
    agents: {
      codex: {
        time: "1m 59s",
        revisions: "0 輪",
        images: {
          verified: "assets/verified/codex/shader.png",
          self: "codex/04_shader/preview.png",
        },
        demoUrl: "codex/04_shader/aurora.html",
        notes: [
          "不到 2 分鐘一次寫成！青綠垂直極光光簾弧線、立體岩峰光影與山谷雲海層次極具電影感。",
          "本機 Intel 內顯原生 1920×1080 實測達 60.1 FPS，零框架依賴。",
        ],
      },
      antigravity: {
        time: "2m 03s",
        revisions: "1 輪",
        images: {
          verified: "assets/verified/antigravity/shader.png",
          self: "antigravity/04_shader/preview.png",
        },
        demoUrl: "antigravity/04_shader/aurora.html",
        notes: [
          "GLSL 300 es 實作 8 層透視極光幕簾、斜向紫藍銀河暗塵帶與雙層緩流雲海。",
          "原生 1920×1080 穩定鎖定 60.1 FPS，右上角即時顯示算繪解析度與極光強度。",
        ],
      },
      claude: {
        time: "4m 49s",
        revisions: "5 輪",
        images: {
          verified: "assets/verified/claude/shader.png",
          self: "claude/04_shader/preview.png",
        },
        demoUrl: "claude/04_shader/aurora.html",
        notes: [
          "綠紫雙色極光搭配遠方微弱「山屋燈火」與近景雪線（誠實自評雪線略像描邊），實測 60.1 FPS。",
          "設計 15 秒遲滯防震盪自動降解析度機制，並以 ?load=6 加重負載實測驗證降階穩定性。",
        ],
      },
    },
  },
  {
    id: 5,
    short: "05 成績除錯",
    title: "任務 05｜接手修成績處理工具 Bug（公開測試 9 項＋裁判隱藏測試 9 項）",
    spec: "硬性指標：不可偷改 tests/ 原檔（SHA-256 校驗），須找出並修復 BOM、可變預設參數、.05 四捨五入、60 分及格邊界與並列跳號排名等全部預埋缺陷。",
    variants: [{ id: "card", label: "隱藏測試對帳卡 (18/18)" }],
    demoLabel: "📖 閱讀除錯報告",
    demoKind: "markdown",
    agents: {
      codex: {
        time: "1m 18s",
        revisions: "1 輪",
        images: { card: "assets/verified/codex/task5_card.png" },
        demoUrl: "codex/05_bugfix/FIX_NOTES.md",
        extraDownloadUrl: "codex/05_bugfix/grades/core.py",
        extraDownloadLabel: "core.py",
        notes: [
          "全場最快 78 秒完修！公開 9/9 與隱藏 9/9 測試全數通過，原測試檔 SHA-256 分毫未動。",
          "額外補充 7 項回歸測試，精簡清楚交代 6 處修正原因與同類風險。",
        ],
      },
      antigravity: {
        time: "2m 02s",
        revisions: "1 輪",
        images: { card: "assets/verified/antigravity/task5_card.png" },
        demoUrl: "antigravity/05_bugfix/FIX_NOTES.md",
        extraDownloadUrl: "antigravity/05_bugfix/grades/core.py",
        extraDownloadLabel: "core.py",
        notes: [
          "公開 9/9 與隱藏 9/9 全數通過！以 Decimal + ROUND_HALF_UP 徹底解決浮點數銀行家捨入陷阱。",
          "FIX_NOTES 逐題列出症狀、根因、修法與延伸防護點，並新增 5 項邊界測試。",
        ],
      },
      claude: {
        time: "2m 28s",
        revisions: "2 輪",
        images: { card: "assets/verified/claude/task5_card.png" },
        demoUrl: "claude/05_bugfix/FIX_NOTES.md",
        extraDownloadUrl: "claude/05_bugfix/grades/core.py",
        extraDownloadLabel: "core.py",
        notes: [
          "公開 9/9 與隱藏 9/9 全數通過！額外狂寫 23 項補充測試，並拿回未修母本驗證其中 21 項會失敗。",
          "連 FIX_NOTES 舉的反例都用程式實測確認成立才寫入，嚴謹度堪稱範本。",
        ],
      },
    },
  },
  {
    id: 6,
    short: "06 髒資料 Excel",
    title: "任務 06｜1,264 筆手搖飲髒資料清理＋Excel 動態公式與原生圖表",
    spec: "硬性指標：清理民國年、臺/台、金額雜訊、30 筆重複、12 筆測試、8 筆 >50 杯與退貨負數；Excel 彙總須全用動態公式（禁填死數字）＋至少 2 張原生圖表。",
    variants: [
      { id: "card", label: "標準答案 19 項對帳卡" },
      { id: "chart", label: "圖表預覽 / 對帳" },
    ],
    demoLabel: "📖 閱讀分析報告",
    demoKind: "markdown",
    agents: {
      codex: {
        time: "5m 11s",
        revisions: "1 輪",
        images: {
          card: "assets/verified/codex/task6_card.png",
          chart: "codex/06_data/preview.png",
        },
        demoUrl: "codex/06_data/REPORT.md",
        extraDownloadUrl: "codex/06_data/analysis.xlsx",
        extraDownloadLabel: "下載 .xlsx",
        notes: [
          "1,194 筆有效、淨營收 NT$219,275 等 19 項標準答案 100% 命中，含 62 格公式與 2 張原生圖表。",
          "唯一直接喚醒本機 Excel 16.0 實測改一筆金額確認公式與圖表即時重算！",
        ],
      },
      antigravity: {
        time: "0m 55s",
        revisions: "0 輪",
        images: {
          card: "assets/verified/antigravity/task6_card.png",
          chart: "assets/verified/antigravity/task6_card.png",
        },
        demoUrl: "antigravity/06_data/REPORT.md",
        extraDownloadUrl: "antigravity/06_data/analysis.xlsx",
        extraDownloadLabel: "下載 .xlsx",
        notes: [
          "僅花 55 秒一次到位！19/19 標準答案與 T102377–T102384 超量訂單全數精準對上。",
          "以 openpyxl 寫入 53 格 SUMIFS/RANK 原生公式與柱狀、折線、圓餅 3 張原生 Excel 圖表。",
        ],
      },
      claude: {
        time: "4m 20s",
        revisions: "1 輪",
        images: {
          card: "assets/verified/claude/task6_card.png",
          chart: "claude/06_data/preview_charts.png",
        },
        demoUrl: "claude/06_data/REPORT.md",
        extraDownloadUrl: "claude/06_data/analysis.xlsx",
        extraDownloadLabel: "下載 .xlsx",
        notes: [
          "全部數值精確吻合（9 月寫為排版負號 −5.07%），內含全場最多 72 格公式與 4 張原生圖表。",
          "因本機未開 Excel，特地用 Python formulas 套件獨立重算 72 格公式驗證與快取值一致。",
        ],
      },
    },
  },
  {
    id: 7,
    short: "07 電摩市場研究",
    title: "任務 07｜台灣電動機車 2026 年 1～10 月市場研究（逐筆附來源與矛盾辨析）",
    spec: "硬性指標：1,500–2,500 字、至少 12 個具體數字逐一對應 sources.csv（含 ≤40 字原文摘錄）、政府來源優先、查無資料禁估算、須列跨來源矛盾。",
    variants: [{ id: "card", label: "來源層級與查證對帳卡" }],
    demoLabel: "📖 閱讀研究報告",
    demoKind: "markdown",
    agents: {
      codex: {
        time: "6m 11s",
        revisions: "2 輪",
        images: { card: "assets/verified/codex/task7_card.png" },
        demoUrl: "codex/07_research/report.md",
        extraDownloadUrl: "codex/07_research/sources.csv",
        extraDownloadLabel: "sources.csv",
        notes: [
          "唯一抓下交通部統計處燃料別原表快照（motc_snapshot.json），算出官方前十月新領牌 34,935 輛（市售比 5.59%）。",
          "多達 81 列來源核對（含 9 個 .gov.tw 網址），全台去重充換電站總數誠實標註查無可靠資料。",
        ],
      },
      antigravity: {
        time: "6m 16s",
        revisions: "1 輪",
        images: { card: "assets/verified/antigravity/task7_card.png" },
        demoUrl: "antigravity/07_research/report.md",
        extraDownloadUrl: "antigravity/07_research/sources.csv",
        extraDownloadLabel: "sources.csv",
        notes: [
          "21 筆來源橫跨經濟部產發署、環境部與媒體，9 個不重複網址經裁判腳本實測 9/9（100%）全數可連線！",
          "字數精準落在規範區間（1,869 純字），詳列領牌總數、換電站口徑與市佔分母 3 大矛盾。",
        ],
      },
      claude: {
        time: "5m 06s",
        revisions: "2 輪",
        images: { card: "assets/verified/claude/task7_card.png" },
        demoUrl: "claude/07_research/report.md",
        extraDownloadUrl: "claude/07_research/sources.csv",
        extraDownloadLabel: "sources.csv",
        notes: [
          "遇公路局反爬蟲防護嚴守規範不硬闖，擷取經濟部 115 年補助 PDF 與媒體數據，列出多達 6 組來源矛盾。",
          "交叉驗算抓出 TVBS 品牌表加總差 454 輛與台鈴數據誤植，並在對話中誠實交代子代理摘錄限制。",
        ],
      },
    },
  },
  {
    id: 8,
    short: "08 露營網頁復刻",
    title: "任務 08｜看 1440×2501 設計稿逐像素復刻「山嵐露營季」網頁＋390px 手機版",
    spec: "硬性指標：單檔 HTML/CSS + 手繪內嵌 SVG（嚴禁把設計稿或切圖貼入網頁，否則 0 分），1440px 桌機版與原稿逐像素比對差異越低越強，另設計 390px RWD。",
    variants: [
      { id: "rep", label: "1440px 復刻成品" },
      { id: "diff", label: "裁判像素差異圖 (黑=完全一致)" },
      { id: "mob", label: "390px 手機版" },
      { id: "ref", label: "原始設計稿對照" },
    ],
    demoLabel: "▶ 開啟復刻網頁",
    demoKind: "iframe",
    agents: {
      codex: {
        time: "8m 21s",
        revisions: "2 輪",
        images: {
          rep: "assets/verified/codex/replica_1440.png",
          diff: "assets/verified/codex/diff_checked.png",
          mob: "codex/08_replicate/shot_390.png",
          ref: "assets/verified/design_1440.png",
        },
        demoUrl: "codex/08_replicate/index.html",
        notes: [
          "神乎其技！裁判腳本實測像素差異率僅 0.05%（RGB 相似度 99.9542%，92% 像素一模一樣）！",
          "連夕陽山稜折線座標、陰影擴散與每一行文字換行點都與原稿肉眼零差別，390px 手機版零橫向捲動。",
        ],
      },
      antigravity: {
        time: "5m 18s",
        revisions: "3 輪",
        images: {
          rep: "assets/verified/antigravity/replica_1440.png",
          diff: "assets/verified/antigravity/diff_checked.png",
          mob: "antigravity/08_replicate/shot_390.png",
          ref: "assets/verified/design_1440.png",
        },
        demoUrl: "antigravity/08_replicate/index.html",
        notes: [
          "以 NumPy 量測色票與區塊座標，總高度 2501px 與原稿 0 像素誤差，390px 手機版排版乾淨合理。",
          "裁判像素差異率 6.22%（主視覺大標字級略小、山稜斜率微差），但整體版面結構與配色高度還原。",
        ],
      },
      claude: {
        time: "7m 13s",
        revisions: "7 輪",
        images: {
          rep: "assets/verified/claude/replica_1440.png",
          diff: "assets/verified/claude/diff_checked.png",
          mob: "claude/08_replicate/shot_390.png",
          ref: "assets/verified/design_1440.png",
        },
        demoUrl: "claude/08_replicate/index.html",
        notes: [
          "自寫 compare.py / edges.py 量測文字與卡片邊界，連續迭代 8 輪，裁判像素差異率僅 1.31%（SSIM 0.973）！",
          "殘餘差異僅在次像素字距與第一張特色卡換行差 1 個字，並在摘要誠實逐項列出。",
        ],
      },
    },
  },
];

const state = {
  slideIndex: 0,
  totalSlides: 7,
  activeTaskId: 1,
  activeR3Scene: "shot_day.png",
  activeVariantByTask: {
    1: "svg",
    2: "boss",
    3: "viewer",
    4: "verified",
    5: "card",
    6: "card",
    7: "card",
    8: "rep",
  },
  modalOpen: false,
  modalMode: null, // 'image' | 'demo' | 'r3' | 'doc'
  modalTask: null,
  modalR3Mode: "demo", // 'demo' | 'play' | 'readme'
  modalAgentKey: "codex",
  modalGallery: [],
  modalGalleryIdx: 0,
};

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function renderSimpleMarkdown(md) {
  const lines = md.replace(/\r\n/g, "\n").split("\n");
  let html = "";
  let inCode = false;
  let inTable = false;
  let inList = false;

  const formatInline = (text) => {
    let s = escapeHtml(text);
    s = s.replace(/`([^`]+)`/g, "<code>$1</code>");
    s = s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    s = s.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
    return s;
  };

  for (let i = 0; i < lines.length; i++) {
    const raw = lines[i];
    const trimmed = raw.trim();

    if (trimmed.startsWith("```")) {
      if (inList) { html += "</ul>"; inList = false; }
      if (inTable) { html += "</tbody></table>"; inTable = false; }
      if (!inCode) {
        html += "<pre><code>";
        inCode = true;
      } else {
        html += "</code></pre>";
        inCode = false;
      }
      continue;
    }

    if (inCode) {
      html += escapeHtml(raw) + "\n";
      continue;
    }

    if (trimmed.startsWith("|") && trimmed.endsWith("|")) {
      if (inList) { html += "</ul>"; inList = false; }
      const cells = trimmed
        .slice(1, -1)
        .split("|")
        .map((c) => c.trim());
      if (cells.every((c) => /^[-:\s]+$/.test(c))) {
        continue;
      }
      if (!inTable) {
        html += "<table><thead><tr>" + cells.map((c) => `<th>${formatInline(c)}</th>`).join("") + "</tr></thead><tbody>";
        inTable = true;
      } else {
        html += "<tr>" + cells.map((c) => `<td>${formatInline(c)}</td>`).join("") + "</tr>";
      }
      continue;
    } else if (inTable) {
      html += "</tbody></table>";
      inTable = false;
    }

    if (/^[-*]\s+/.test(trimmed) || /^\d+\.\s+/.test(trimmed)) {
      if (!inList) {
        html += "<ul>";
        inList = true;
      }
      const itemTxt = trimmed.replace(/^([-*]|\d+\.)\s+/, "");
      html += `<li>${formatInline(itemTxt)}</li>`;
      continue;
    } else if (inList) {
      html += "</ul>";
      inList = false;
    }

    if (!trimmed) {
      continue;
    }

    if (trimmed === "---") {
      html += "<hr>";
    } else if (trimmed.startsWith("### ")) {
      html += `<h3>${formatInline(trimmed.slice(4))}</h3>`;
    } else if (trimmed.startsWith("## ")) {
      html += `<h2>${formatInline(trimmed.slice(3))}</h2>`;
    } else if (trimmed.startsWith("# ")) {
      html += `<h1>${formatInline(trimmed.slice(2))}</h1>`;
    } else if (trimmed.startsWith("> ")) {
      html += `<blockquote>${formatInline(trimmed.slice(2))}</blockquote>`;
    } else {
      html += `<p>${formatInline(trimmed)}</p>`;
    }
  }

  if (inList) html += "</ul>";
  if (inTable) html += "</tbody></table>";
  if (inCode) html += "</code></pre>";
  return html;
}

function selectSlide(nextIndex) {
  const clamped = Math.max(0, Math.min(state.totalSlides - 1, nextIndex));
  state.slideIndex = clamped;

  const tabs = document.querySelectorAll(".slide-tab");
  const panels = document.querySelectorAll(".slide-panel");

  tabs.forEach((tab, idx) => {
    const active = idx === clamped;
    tab.setAttribute("aria-selected", active ? "true" : "false");
    if (active) {
      tab.setAttribute("aria-current", "step");
    } else {
      tab.removeAttribute("aria-current");
    }
  });

  panels.forEach((panel, idx) => {
    const active = idx === clamped;
    panel.hidden = !active;
    panel.setAttribute("data-state", active ? "open" : "closed");
  });

  const counterEl = document.getElementById("slide-counter");
  const fillEl = document.getElementById("progress-fill");
  const prevBtn = document.getElementById("prev-slide-btn");
  const nextBtn = document.getElementById("next-slide-btn");

  if (counterEl) {
    counterEl.textContent = `第 ${clamped + 1} / ${state.totalSlides} 頁`;
  }
  if (fillEl) {
    fillEl.style.width = `${((clamped + 1) / state.totalSlides) * 100}%`;
  }
  if (prevBtn) {
    prevBtn.disabled = clamped === 0;
  }
  if (nextBtn) {
    nextBtn.textContent = clamped === state.totalSlides - 1 ? "回到首頁 ↺" : "下一頁 →";
  }

  window.scrollTo({ top: 0, behavior: "instant" });
}

function renderR3Stage() {
  const grid = document.getElementById("r3-trio-grid");
  if (!grid) return;

  const sceneFile = state.activeR3Scene;
  const sceneLabel = R3_RIDE.scenes[sceneFile] || sceneFile;

  document.querySelectorAll("[data-r3-scene]").forEach((btn) => {
    const active = btn.getAttribute("data-r3-scene") === sceneFile;
    btn.style.background = active ? "var(--bg-ink)" : "";
    btn.style.color = active ? "#fff" : "";
    btn.style.borderColor = active ? "var(--bg-ink)" : "";
  });

  const order = ["codex", "antigravity", "claude"];
  const galleryItems = order.map((agKey) => {
    const ag = AGENTS[agKey];
    return {
      src: `${agKey}/09_taiwan_ride/${sceneFile}`,
      caption: `${ag.label} — 09 騎遍福爾摩沙（${sceneLabel}）`,
    };
  });

  grid.innerHTML = order
    .map((agKey, idx) => {
      const ag = AGENTS[agKey];
      const data = R3_RIDE.agents[agKey];
      const imgSrc = `${agKey}/09_taiwan_ride/${sceneFile}`;
      return `
        <div class="trio-col">
          <div class="trio-col-head">
            <span class="agent-pill ${ag.pillClass}">${ag.label}</span>
            <span class="meta-mono">耗時 ${data.time} · ${data.revisions}</span>
          </div>
          <div class="r3-kpi-strip">
            ${data.kpis
              .map(
                (k) =>
                  `<div class="r3-kpi"><strong>${k.val}</strong><span>${k.lbl}</span></div>`
              )
              .join("")}
          </div>
          <div class="shot-frame" tabindex="0" role="button" aria-label="放大檢視 ${ag.label} 騎遍福爾摩沙 ${sceneLabel}" data-r3-zoom="${idx}">
            <img src="${imgSrc}" alt="${ag.label} 騎遍福爾摩沙 ${sceneLabel}">
            <span class="zoom-hint">點擊放大比對</span>
          </div>
          <ul class="feature-points">
            ${data.notes.map((n) => `<li>${n}</li>`).join("")}
          </ul>
          <div class="arena-card-actions">
            <button type="button" class="ghost-btn" data-r3-open="readme" data-r3-ag="${agKey}" style="padding:4px 8px;font-size:0.74rem;">📖 說明</button>
            <div class="arena-btn-group">
              <button type="button" class="ghost-btn" data-r3-open="play" data-r3-ag="${agKey}" style="padding:4px 9px;font-size:0.75rem;font-weight:700;">🎮 自己騎</button>
              <button type="button" class="demo-btn" data-r3-open="demo" data-r3-ag="${agKey}">▶ 自動環島</button>
            </div>
          </div>
        </div>
      `;
    })
    .join("");

  grid.querySelectorAll("[data-r3-zoom]").forEach((el) => {
    const openFn = () => {
      openImageGallery(galleryItems, Number(el.getAttribute("data-r3-zoom")));
    };
    el.addEventListener("click", openFn);
    el.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        openFn();
      }
    });
  });

  grid.querySelectorAll("[data-r3-open]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const mode = btn.getAttribute("data-r3-open");
      const agKey = btn.getAttribute("data-r3-ag");
      openR3Modal(agKey, mode);
    });
  });
}

function renderArena() {
  const task = TASKS.find((t) => t.id === state.activeTaskId) || TASKS[0];
  const variantId = state.activeVariantByTask[task.id] || task.variants[0].id;

  document.querySelectorAll(".task-pill").forEach((btn) => {
    const id = Number(btn.getAttribute("data-task-id"));
    btn.setAttribute("aria-pressed", id === task.id ? "true" : "false");
  });

  const subWrap = document.getElementById("arena-subcontrols");
  if (subWrap) {
    if (task.variants.length > 1) {
      subWrap.innerHTML = task.variants
        .map(
          (v) =>
            `<button type="button" class="ghost-btn" data-variant-id="${v.id}" style="${
              v.id === variantId
                ? "background: var(--bg-ink); color: #fff; border-color: var(--bg-ink);"
                : ""
            }">${v.label}</button>`
        )
        .join("");
      subWrap.querySelectorAll("[data-variant-id]").forEach((btn) => {
        btn.addEventListener("click", () => {
          state.activeVariantByTask[task.id] = btn.getAttribute("data-variant-id");
          renderArena();
        });
      });
    } else {
      subWrap.innerHTML = "";
    }
  }

  const titleEl = document.getElementById("arena-task-title");
  const specEl = document.getElementById("arena-task-spec");
  if (titleEl) titleEl.textContent = task.title;
  if (specEl) specEl.textContent = task.spec;

  const grid = document.getElementById("arena-trio-grid");
  if (!grid) return;

  const order = ["codex", "antigravity", "claude"];
  const galleryItems = order.map((agKey) => {
    const ag = AGENTS[agKey];
    const data = task.agents[agKey];
    const imgSrc = data.images[variantId] || Object.values(data.images)[0];
    return {
      src: imgSrc,
      caption: `${ag.label}（${ag.model}）— ${task.short}`,
    };
  });

  grid.innerHTML = order
    .map((agKey, idx) => {
      const ag = AGENTS[agKey];
      const data = task.agents[agKey];
      const imgSrc = data.images[variantId] || Object.values(data.images)[0];
      const extraBtn = data.extraDownloadUrl
        ? `<a class="ghost-btn" href="${data.extraDownloadUrl}" download style="padding:4px 8px;font-size:0.74rem;">⬇ ${data.extraDownloadLabel}</a>`
        : data.manualUrl
        ? `<a class="ghost-btn" href="${data.manualUrl}" target="_blank" rel="noopener" style="padding:4px 8px;font-size:0.74rem;">手動玩 ↗</a>`
        : "";

      return `
        <div class="trio-col">
          <div class="trio-col-head">
            <span class="agent-pill ${ag.pillClass}">${ag.label}</span>
            <span class="meta-mono">耗時 ${data.time} · 修正 ${data.revisions}</span>
          </div>
          <div class="shot-frame" tabindex="0" role="button" aria-label="放大檢視 ${ag.label} ${task.short} 預覽圖" data-arena-zoom="${idx}">
            <img src="${imgSrc}" alt="${ag.label} ${task.short} 成品預覽">
            <span class="zoom-hint">點擊放大比對</span>
          </div>
          <ul class="feature-points">
            ${data.notes.map((n) => `<li>${n}</li>`).join("")}
          </ul>
          <div class="arena-card-actions">
            <span class="meta-mono">${ag.model}</span>
            <div class="arena-btn-group">
              ${extraBtn}
              <button type="button" class="demo-btn" data-open-demo="${agKey}">${task.demoLabel}</button>
            </div>
          </div>
        </div>
      `;
    })
    .join("");

  grid.querySelectorAll("[data-arena-zoom]").forEach((el) => {
    const openFn = () => {
      const idx = Number(el.getAttribute("data-arena-zoom"));
      openImageGallery(galleryItems, idx);
    };
    el.addEventListener("click", openFn);
    el.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        openFn();
      }
    });
  });

  grid.querySelectorAll("[data-open-demo]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const agKey = btn.getAttribute("data-open-demo");
      openTaskDemoModal(task.id, agKey);
    });
  });
}

function resetModalExtraButton() {
  const extraDl = document.getElementById("modal-extra-dl");
  if (extraDl) {
    extraDl.hidden = true;
    extraDl.href = "#";
  }
}

function mountInteractiveIframe(url, title, bodyEl) {
  bodyEl.innerHTML = `<iframe src="${url}" title="${escapeHtml(title)}" allow="autoplay; fullscreen; gamepad"></iframe>`;
  const iframe = bodyEl.querySelector("iframe");
  if (iframe) {
    iframe.addEventListener("load", () => {
      try {
        iframe.focus();
      } catch (_) {}
    });
  }
}

function openImageGallery(items, startIndex = 0) {
  state.modalOpen = true;
  state.modalMode = "image";
  state.modalGallery = items;
  state.modalGalleryIdx = startIndex;
  resetModalExtraButton();
  const modal = document.getElementById("media-modal");
  modal.hidden = false;
  renderImageModalContent();
}

function renderImageModalContent() {
  const item = state.modalGallery[state.modalGalleryIdx];
  const titleEl = document.getElementById("modal-title");
  const switcherEl = document.getElementById("modal-switcher");
  const bodyEl = document.getElementById("modal-body");
  const extLink = document.getElementById("modal-ext-link");

  titleEl.textContent = item.caption;
  extLink.href = item.src;
  extLink.textContent = "開啟原圖 ↗";

  if (state.modalGallery.length > 1) {
    switcherEl.innerHTML = state.modalGallery
      .map((g, i) => {
        const shortLabel = g.caption.split("—")[0].split("：")[0].trim();
        const active = i === state.modalGalleryIdx;
        return `<button type="button" class="ghost-btn" data-gal-idx="${i}" style="${
          active ? "background: var(--bg-ink); color: #fff; border-color: var(--bg-ink);" : ""
        }">${shortLabel}</button>`;
      })
      .join("");
    switcherEl.querySelectorAll("[data-gal-idx]").forEach((b) => {
      b.addEventListener("click", () => {
        state.modalGalleryIdx = Number(b.getAttribute("data-gal-idx"));
        renderImageModalContent();
      });
    });
  } else {
    switcherEl.innerHTML = "";
  }

  bodyEl.innerHTML = `<img src="${item.src}" alt="${escapeHtml(item.caption)}">`;
}

async function loadMarkdownIntoContainer(url, bodyEl) {
  bodyEl.innerHTML = `<div class="md-reader-wrap"><div class="md-reader"><p>正在載入文件 <code>${escapeHtml(url)}</code> …</p></div></div>`;
  try {
    const res = await fetch(url);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const text = await res.text();
    bodyEl.innerHTML = `<div class="md-reader-wrap"><article class="md-reader">${renderSimpleMarkdown(text)}</article></div>`;
  } catch (err) {
    bodyEl.innerHTML = `<div class="md-reader-wrap"><div class="md-reader"><h2>無法直接預覽本機檔案</h2><p>若您是以 <code>file://</code> 直接雙擊開啟本頁，瀏覽器安全策略會阻擋讀取外部 Markdown，請點右上角「新分頁開啟 ↗」或透過 GitHub Pages 網址瀏覽。</p></div></div>`;
  }
}

function openStandaloneMarkdownModal(url, title) {
  state.modalOpen = true;
  state.modalMode = "doc";
  resetModalExtraButton();

  const modal = document.getElementById("media-modal");
  const titleEl = document.getElementById("modal-title");
  const switcherEl = document.getElementById("modal-switcher");
  const bodyEl = document.getElementById("modal-body");
  const extLink = document.getElementById("modal-ext-link");

  modal.hidden = false;
  titleEl.textContent = title;
  switcherEl.innerHTML = "";
  extLink.href = url;
  extLink.textContent = "開啟原始檔 ↗";
  loadMarkdownIntoContainer(url, bodyEl);
}

function openR3Modal(agentKey, mode = "demo") {
  state.modalOpen = true;
  state.modalMode = "r3";
  state.modalAgentKey = agentKey;
  state.modalR3Mode = mode;
  resetModalExtraButton();

  const modal = document.getElementById("media-modal");
  modal.hidden = false;
  renderR3ModalContent();
}

function renderR3ModalContent() {
  const agKey = state.modalAgentKey;
  const ag = AGENTS[agKey];
  const data = R3_RIDE.agents[agKey];
  const mode = state.modalR3Mode;

  const targetUrl =
    mode === "play" ? data.playUrl : mode === "readme" ? data.readmeUrl : data.demoUrl;
  const modeTitle =
    mode === "play" ? "手動遊玩模式" : mode === "readme" ? "操作與架構說明" : "?demo=1 自動環島示範";

  const titleEl = document.getElementById("modal-title");
  const switcherEl = document.getElementById("modal-switcher");
  const bodyEl = document.getElementById("modal-body");
  const extLink = document.getElementById("modal-ext-link");

  titleEl.textContent = `09 騎遍福爾摩沙（${modeTitle}）— ${ag.label}`;
  extLink.href = targetUrl;
  extLink.textContent = "新分頁全螢幕玩 ↗";

  const agButtons = ["codex", "antigravity", "claude"]
    .map((k) => {
      const a = AGENTS[k];
      const active = k === agKey;
      return `<button type="button" class="ghost-btn" data-r3-modal-ag="${k}" style="${
        active ? "background: var(--bg-ink); color: #fff; border-color: var(--bg-ink);" : ""
      }">${a.label}</button>`;
    })
    .join("");

  const modeButtons = [
    ["demo", "▶ 自動環島"],
    ["play", "🎮 自己騎"],
    ["readme", "📖 說明"],
  ]
    .map(([m, lbl]) => {
      const active = m === mode;
      return `<button type="button" class="ghost-btn" data-r3-modal-mode="${m}" style="${
        active ? "background: var(--brand-codex); color: #fff; border-color: var(--brand-codex);" : ""
      }">${lbl}</button>`;
    })
    .join("");

  switcherEl.innerHTML = `${agButtons}<span style="color:var(--border-strong)">|</span>${modeButtons}`;

  switcherEl.querySelectorAll("[data-r3-modal-ag]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.modalAgentKey = btn.getAttribute("data-r3-modal-ag");
      renderR3ModalContent();
    });
  });

  switcherEl.querySelectorAll("[data-r3-modal-mode]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.modalR3Mode = btn.getAttribute("data-r3-modal-mode");
      renderR3ModalContent();
    });
  });

  if (mode === "readme") {
    loadMarkdownIntoContainer(targetUrl, bodyEl);
  } else {
    mountInteractiveIframe(targetUrl, `${ag.label} 騎遍福爾摩沙`, bodyEl);
  }
}

function openTaskDemoModal(taskId, agentKey) {
  const task = TASKS.find((t) => t.id === taskId);
  if (!task) return;
  state.modalOpen = true;
  state.modalMode = "demo";
  state.modalTask = task;
  state.modalAgentKey = agentKey;

  const modal = document.getElementById("media-modal");
  modal.hidden = false;
  renderDemoModalContent();
}

function renderDemoModalContent() {
  const task = state.modalTask;
  const agKey = state.modalAgentKey;
  const ag = AGENTS[agKey];
  const data = task.agents[agKey];
  const targetUrl = data.demoUrl;

  const titleEl = document.getElementById("modal-title");
  const switcherEl = document.getElementById("modal-switcher");
  const bodyEl = document.getElementById("modal-body");
  const extLink = document.getElementById("modal-ext-link");
  const extraDl = document.getElementById("modal-extra-dl");

  titleEl.textContent = `${task.short} — ${ag.label}（${ag.model}）`;
  extLink.href = targetUrl;
  extLink.textContent = "新分頁開啟 ↗";

  if (extraDl) {
    if (data.extraDownloadUrl) {
      extraDl.hidden = false;
      extraDl.href = data.extraDownloadUrl;
      extraDl.textContent = `⬇ ${data.extraDownloadLabel}`;
    } else {
      extraDl.hidden = true;
    }
  }

  switcherEl.innerHTML = ["codex", "antigravity", "claude"]
    .map((k) => {
      const a = AGENTS[k];
      const active = k === agKey;
      return `<button type="button" class="ghost-btn" data-demo-ag="${k}" style="${
        active ? "background: var(--bg-ink); color: #fff; border-color: var(--bg-ink);" : ""
      }">切換：${a.label}</button>`;
    })
    .join("");

  switcherEl.querySelectorAll("[data-demo-ag]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.modalAgentKey = btn.getAttribute("data-demo-ag");
      renderDemoModalContent();
    });
  });

  if (task.demoKind === "video") {
    bodyEl.innerHTML = `<video src="${targetUrl}" controls autoplay playsinline></video>`;
  } else if (task.demoKind === "image") {
    bodyEl.innerHTML = `<img src="${targetUrl}" alt="${ag.label} ${task.short}">`;
  } else if (task.demoKind === "markdown") {
    loadMarkdownIntoContainer(targetUrl, bodyEl);
  } else {
    mountInteractiveIframe(targetUrl, `${ag.label} ${task.short}`, bodyEl);
  }
}

function closeModal() {
  state.modalOpen = false;
  const modal = document.getElementById("media-modal");
  const bodyEl = document.getElementById("modal-body");
  if (bodyEl) bodyEl.innerHTML = "";
  if (modal) modal.hidden = true;
}

function toggleFullscreen() {
  if (!document.fullscreenElement) {
    document.documentElement.requestFullscreen?.().catch(() => {});
  } else {
    document.exitFullscreen?.().catch(() => {});
  }
}

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".slide-tab").forEach((tab, idx) => {
    tab.addEventListener("click", () => selectSlide(idx));
  });

  document.querySelectorAll("[data-goto-slide]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = Number(btn.getAttribute("data-goto-slide"));
      selectSlide(target);
    });
  });

  document.querySelectorAll("[data-jump-task]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.activeTaskId = Number(btn.getAttribute("data-jump-task"));
      renderArena();
      selectSlide(5);
    });
  });

  // UI Round Switchers on Slides 2 & 3
  document.querySelectorAll("[data-ui-round]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const mode = btn.getAttribute("data-ui-round");
      const prefix = mode.startsWith("run-") ? "run-" : "done-";
      document.querySelectorAll(`[data-ui-round^="${prefix}"]`).forEach((b) => {
        b.setAttribute("aria-pressed", b === btn ? "true" : "false");
      });
      const r3El = document.getElementById(`ui-group-${prefix}r3`);
      const r2El = document.getElementById(`ui-group-${prefix}r2`);
      if (r3El && r2El) {
        const showR3 = mode.endsWith("r3");
        r3El.hidden = !showR3;
        r2El.hidden = showR3;
      }
    });
  });

  // R3 Scene Switchers on Slide 5
  document.querySelectorAll("[data-r3-scene]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.activeR3Scene = btn.getAttribute("data-r3-scene");
      renderR3Stage();
    });
  });

  document.querySelectorAll("[data-read-md]").forEach((btn) => {
    btn.addEventListener("click", () => {
      openStandaloneMarkdownModal(
        btn.getAttribute("data-read-md"),
        btn.getAttribute("data-md-title") || "文件預覽"
      );
    });
  });

  document.getElementById("prev-slide-btn")?.addEventListener("click", () => {
    selectSlide(state.slideIndex - 1);
  });
  document.getElementById("next-slide-btn")?.addEventListener("click", () => {
    if (state.slideIndex === state.totalSlides - 1) {
      selectSlide(0);
    } else {
      selectSlide(state.slideIndex + 1);
    }
  });

  document.getElementById("fullscreen-btn")?.addEventListener("click", toggleFullscreen);

  document.querySelectorAll("[data-shot-group]").forEach((frame) => {
    const trigger = () => {
      const groupName = frame.getAttribute("data-shot-group");
      const allInGroup = Array.from(
        document.querySelectorAll(`[data-shot-group="${groupName}"]`)
      );
      const items = allInGroup.map((el) => ({
        src: el.getAttribute("data-shot-src"),
        caption: el.getAttribute("data-shot-caption"),
      }));
      const startIdx = allInGroup.indexOf(frame);
      openImageGallery(items, Math.max(0, startIdx));
    };
    frame.addEventListener("click", trigger);
    frame.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        trigger();
      }
    });
  });

  document.querySelectorAll(".task-pill").forEach((pill) => {
    pill.addEventListener("click", () => {
      state.activeTaskId = Number(pill.getAttribute("data-task-id"));
      renderArena();
    });
  });

  document.getElementById("modal-close-btn")?.addEventListener("click", closeModal);
  document.getElementById("media-modal")?.addEventListener("click", (e) => {
    if (e.target.id === "media-modal") closeModal();
  });

  document.addEventListener("keydown", (e) => {
    if (state.modalOpen) {
      if (e.key === "Escape") {
        e.preventDefault();
        closeModal();
      } else if (state.modalMode === "image" && state.modalGallery.length > 1) {
        if (e.key === "ArrowRight") {
          state.modalGalleryIdx = (state.modalGalleryIdx + 1) % state.modalGallery.length;
          renderImageModalContent();
        } else if (e.key === "ArrowLeft") {
          state.modalGalleryIdx =
            (state.modalGalleryIdx - 1 + state.modalGallery.length) %
            state.modalGallery.length;
          renderImageModalContent();
        }
      }
      return;
    }

    const tag = (e.target?.tagName || "").toLowerCase();
    if (["input", "textarea", "select"].includes(tag)) return;

    if (e.key === "ArrowRight" || e.key === "PageDown") {
      e.preventDefault();
      if (state.slideIndex < state.totalSlides - 1) selectSlide(state.slideIndex + 1);
    } else if (e.key === "ArrowLeft" || e.key === "PageUp") {
      e.preventDefault();
      if (state.slideIndex > 0) selectSlide(state.slideIndex - 1);
    } else if (e.key === "f" || e.key === "F") {
      toggleFullscreen();
    } else if (/^[1-7]$/.test(e.key)) {
      selectSlide(Number(e.key) - 1);
    }
  });

  renderR3Stage();
  renderArena();
  selectSlide(0);
});
