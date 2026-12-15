# Christmas-gifts

## 等圣诞 · for Yara

`index.html` 是一个单文件、完全离线的圣诞预热页面（字体、声音、画面都在文件里，不依赖任何外部资源）。

- 12 月 15 日到 25 日，每天解锁一盏灯（按手机本地日期），按住点亮后，雪夜小院里多一样东西，并弹出当天的一张小卡片。
- 错过的日子可以按顺序补点；进度保存在 `localStorage`。
- 12 月 25 日点亮树顶的星星，有完整的收尾动画，树下三个盒子可以拆开。
- 声音由 Web Audio API 实时合成，第一次触摸后才开始播放，右上角可静音。

### 修改与构建

源文件在 `src/index.src.html`。改完后运行：

```bash
pip install fonttools brotli
python3 tools/build.py /path/to/LXGWWenKai-Regular.ttf
```

构建脚本会按页面实际用到的字符对字体做子集化，并以 base64 内嵌进 `index.html`。

字体：[霞鹜文楷 LXGW WenKai](https://github.com/lxgw/LxgwWenKai)、[Cormorant Garamond](https://fonts.google.com/specimen/Cormorant+Garamond)，均为 SIL Open Font License 1.1。
