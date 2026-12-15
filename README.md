# Christmas-gifts

## 雪 · for Yara

`index.html` 是一个单文件、完全离线的圣诞预热短片（字体、声音、画面都在文件里，不依赖任何外部资源）。

- 轻触一次开始，之后约 45 秒自动播放，不需要任何操作。
- 黑暗里一颗光点结晶成一片雪花，枝杈随音乐一根根长出来；镜头后拉、对焦，整片月下雪谷和小村子在高潮处变清晰，接着出现一两句话，最后停在落雪的画面上，可以点「再看一次」。
- 画面用 WebGL2 实时渲染（雪花、景深、光斑、粒子、泛光），手机竖屏优先；不支持 WebGL2 的设备会显示简化的落雪版本。
- 声音由 Web Audio API 实时合成并和画面同步，右上角可静音（会记住选择）。

### 改那两句话

打开 `src/index.src.html`（或直接打开 `index.html`），最上面 `<head>` 里第一个 `<script>`：

```js
const LINE_1 = '我们的第一个圣诞，快到了。';
const LINE_2 = '圣诞快乐，Yara。';
```

只改单引号里的字。只想留一句，就把 `LINE_1` 改成 `''`。

### 构建

```bash
pip install fonttools brotli
python3 tools/build.py /path/to/LXGWWenKai-Light.ttf          # 生成 index.html
python3 tools/build.py /path/to/LXGWWenKai-Light.ttf --dev dev.html   # 带调试参数（?freeze=秒数 等）
```

构建脚本会对字体做子集化（GB2312 常用字 + 页面里用到的字，所以直接改 `index.html` 里的句子一般也能正常显示），并以 base64 内嵌进 `index.html`。

字体：[霞鹜文楷 LXGW WenKai](https://github.com/lxgw/LxgwWenKai)、[Cormorant Garamond](https://fonts.google.com/specimen/Cormorant+Garamond)，均为 SIL Open Font License 1.1。
