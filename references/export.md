# 导出：PDF 与长图

## 先算宽度，再选载体

| 载体 | 可用宽度 | vs 网页 | 结论 |
| --- | --- | --- | --- |
| 网页容器 | ≈41cm | 100% | 原排版 |
| A4 竖版 | 18.4cm | 46% | 正文得压到 ~7.6px，不可读 |
| A4 横版 | 28.1cm | 71% | 字号缩到 71% 仍可读，能打印 |
| 长图 1536px | 固定像素 | 100% | 观感一致，但不可分页打印 |

要打印 → A4 竖版单栏 PDF（默认）；要屏幕看/发微信 → 长图；要打印又要双栏 → 横版 A4，字号整体乘 0.71。

## PDF（Chromium headless）

```bash
bash scripts/export-pdf.sh "<html>" "<out.pdf>"
```

用户自己执行时给 PowerShell 等价命令：

```powershell
& "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --headless=new --disable-gpu --no-pdf-header-footer --run-all-compositor-stages-before-draw --virtual-time-budget=8000 --print-to-pdf="C:\Users\Yanz\Desktop\out.pdf" "file:///C:/Users/Yanz/Desktop/x.html"
```

只选 Chromium 系（Edge 优先，Windows 自带）。wkhtmltopdf 与 WeasyPrint 都不支持 CSS grid，双栏会塌成竖排；Playwright/Puppeteer 底层同一个 Chromium，多一层依赖没有收益。

**纸型只能由 CSS 决定**：`--print-to-pdf` 没有纸型参数，`@page{size:A4;margin:12mm 13mm}` 已写进模板 print 块（`verify.py` 会断言它还在），缺了就是美制 Letter 612×792pt，从命令行看不出来。

导出后一条命令查完三项（页数 / A4 纸型 / 中文可抽取 + 有没有印 file:// 页眉页脚）：

```bash
python scripts/verify.py --pdf "<out.pdf>"
#  · PDF: 6 页, 209.9 x 297.0 mm
# --- 0 fail
```

尺寸不对就是 `@page` 没生效（Letter 是 215.9×279.4mm），别去调浏览器参数。实测：同一份 html 去掉 `@page` 再导，`verify.py --pdf` 直接 `FAIL 纸型不是 A4：215.9 x 279.4 mm`。

## 长图（保留网页双栏观感）

```bash
python scripts/html-to-longshot.py "<html>" "<scratch>/x_full.png" 1560
```

底层是 CDP `Page.captureScreenshot` + `captureBeyondViewport: true`。截图高度受 Chromium 上限约束约 16000px；超了分段截再拼。

超过约 8000px 高时按空白行切成 2–5 段（`scripts/slice-image.py`，在切点 ±500px 内找整行单色背景，避免切断段落），先给一张整图确认，再问是否要分段。

## 交给收件人时的两套口径

- 桌面（双击打开）：给 `.html` 绝对路径 + `MEDIA:`，附一句"下载后双击打开，Ctrl+P 导出 PDF；图宽设置只在你本机生效——你自己 Ctrl+P 会带上调过的比例，随件附的 PDF / 长图 / 转发一律按 100% 默认宽度"
- 微信：`.html` 是**文档附件**不是网页；长图会压成窄条，超过 8000px 主动分段。长图与 PDF 都是 headless 生成、读不到读者调过的图宽，一律 100% 默认宽度
