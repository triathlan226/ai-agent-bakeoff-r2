# -*- coding: utf-8 -*-
"""gallery 用預覽圖：以 matplotlib 依 _results.json 重繪（analysis.xlsx 內為原生 Excel 圖表）。"""
import json, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
HERE = os.path.dirname(os.path.abspath(__file__))
font_manager.fontManager.addfont("C:/Windows/Fonts/msjh.ttc")
plt.rcParams["font.family"] = "Microsoft JhengHei"
r = json.load(open(os.path.join(HERE, "_results.json"), encoding="utf-8"))
fig, ax = plt.subplots(2, 2, figsize=(13, 8.5), dpi=110)
st = sorted(r["store_revenue"].items(), key=lambda x: -x[1])
b = ax[0, 0].bar([k for k, _ in st], [v for _, v in st], color="#2E75B6"); ax[0, 0].bar_label(b, fmt="{:,.0f}")
ax[0, 0].set_title("各門市第 3 季淨營收（元）")
m = r["month_revenue"]; xs = ["7 月", "8 月", "9 月"]; ys = [m["7"], m["8"], m["9"]]
ax[0, 1].plot(xs, ys, marker="o", color="#C55A11", lw=2.5)
for x, y in zip(xs, ys): ax[0, 1].annotate(f"{y:,}", (x, y), textcoords="offset points", xytext=(0, 8), ha="center")
ax[0, 1].set_title(f"月營收（8 月 {r['mom_pct']['8']:+.2f}%，9 月 {r['mom_pct']['9']:+.2f}%）"); ax[0, 1].set_ylim(65000, 78000)
p = r["pay_share_pct"]; ax[1, 0].pie(list(p.values()), labels=[f"{k}\n{v:.2f}%" for k, v in p.items()], startangle=90,
                                    colors=["#7F7F7F", "#06C755", "#2E75B6", "#F4B183"]); ax[1, 0].set_title("付款方式淨營收佔比")
it = r["item_rank"][::-1]; b = ax[1, 1].barh(it, [r["item_cups"][i] for i in it], color="#548235"); ax[1, 1].bar_label(b)
ax[1, 1].set_title("各品項淨杯數")
fig.suptitle(f"茶語時光 2026Q3：有效 {r['valid_rows']:,} 筆　淨營收 NT${r['net_revenue']:,}", fontsize=16, fontweight="bold")
fig.tight_layout(); fig.savefig(os.path.join(HERE, "preview_charts.png"))
