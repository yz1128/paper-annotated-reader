# 交互自检配方（配色 / 插图缩放 / 进度条）

交付件里的交互全是原生 JS，没有框架也没有测试。`node --check` 只证明语法合法；**跑没跑起来只能在浏览器里点一遍并回读状态**。

## 三个交互的状态键

| 机制 | 状态键 | 范围 / 取值 | 备注 |
| --- | --- | --- | --- |
| 三档配色 | `localStorage['par-theme']`、`documentElement.dataset.theme` | `light` / `sepia` / `dark`（`light` 时删除属性） | 首屏脚本先于绘制读，无值走 `prefers-color-scheme`；另设 `data-theme-set` 标记「用户选过」 |
| 插图缩放 | `localStorage['par-figw']`（JSON `{figId: '90'}`）、`img.style.width` | 30–100，步长 10，`100` = `min(原图宽, 栏宽)`（适应栏宽的最大显示尺寸：桌面等于原图，窄屏不是） | 点百分比复位；端点禁用按钮；`resize` 重算 |
| 进度条 / 回顶 | `.style.width`、`.toTop.on` | 无持久化 | 与配色共用同一段增强脚本，脚本一死全瘫 |

## 回读片段

点完立刻读 computed，不要拿截图当证据（截图看不出 4.2 的对比度，也看不出宽了 6px）：

```js
// 配色
document.querySelector('.themes button[data-th="sepia"]').click();
JSON.stringify({bg: getComputedStyle(document.body).backgroundColor,
  pressed: [...document.querySelectorAll('.themes button')].map(b => b.dataset.th + ':' + b.getAttribute('aria-pressed'))})

// 插图缩放：一次读三张，确认各按自己的原图宽算
[...document.querySelectorAll('figure.fig')].map(f => ({id: f.id, nat: f.querySelector('img').naturalWidth,
  w: Math.round(f.querySelector('img').clientWidth), pct: f.querySelector('.fig-pct').textContent}))

// 缩小按钮到底端后应 disabled
[document.querySelector('#f-fig1 [data-step="-1"]').disabled, document.querySelector('#f-fig1 [data-step="1"]').disabled]
```

进度条要等一帧再读——`window.scrollTo` 后同步读 `style.width` 拿到的是空串：

```js
window.scrollTo(0, 2500); /* sleep 0.5s */ document.getElementById('progress').style.width
```

## 小屏必须单独验

`cdp('Emulation.setDeviceMetricsOverride', width=390, height=844, deviceScaleFactor=2, mobile=True)`，然后**重跑同一组缩放断言**。容器窄下来以后「按百分比算宽度」的基准会变，桌面全对、手机上按了没反应的模型错误只有这一步能抓到（见 pitfalls「缩放基准」）。同时读 `document.documentElement.scrollWidth > window.innerWidth` 判横向溢出，`resize` 之后要重新 dispatch 事件让脚本重算。

## 打印态：两个条件必须同时构造，并用负例自证

打印相关样式（print 块里对 `display` / `filter` 的撤销）**只在「暗色 + print」这条组合路径上出错**。两条看似合理的验法都是废的：

- 「重导 PDF 看像素亮度」恒通过——导出链是独立 headless profile，`data-theme` 压根不进 DOM，图本来就没被压暗。
- 屏幕态读 `getComputedStyle().filter` 恒失败——读到 `brightness(.86)` 正是用户要的屏幕效果，会诱导人删掉效果去凑 `none`。

正确配方（读的是同一份文件，只是把两个条件同时拉起来）：

```js
// 1) 手动进暗色（localStorage 可能是 light）
document.documentElement.setAttribute('data-theme','dark');
// 2) 把媒体类型切到 print
cdp('Emulation.setEmulatedMedia', media='print', features=[{'name':'prefers-color-scheme','value':'dark'}])
// 3) 回读：应为 none
js("getComputedStyle(document.querySelector('.fig img')).filter")
// 4) 负例：从 CSSOM 删掉 print 块里那条规则，必须读回 brightness(0.86)
//    否则「读到 none」可能只是没进暗色档，证明不了修复
```

负例片段的要点是遍历 `document.styleSheets` → 找 `r.media.mediaText` 含 `print` 的 `CSSMediaRule` → 倒序 `deleteRule(i)` 掉含目标属性的那条，再读一次 computed。测完 `setEmulatedMedia(media='', features=[{'name':'prefers-color-scheme','value':'light'}])` 复位。

**`display:none` 的控件另有一条更硬的机器证据**：把 PDF 文本层抽出来 grep 控件字（`− 100% +`、旧文案），抽到就是没隐藏——`display:none` 的内容不会被绘制。截图会放过它（控件字小、贴着图注），文本层不会。

## 脚本整段不执行时怎么定位

症状是「所有交互一起失效」——进度条不动、回顶不亮、配色按钮无反应。先怀疑顶层变量名：`const top / self / window / document / name / length / parent / frames / status` 撞 window 的不可配置属性，整段 `<script>` 直接 SyntaxError。`verify.py:check_globals` 会静态拦，改完名字再回读一次真实状态确认恢复。
