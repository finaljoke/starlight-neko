# Starlight Neko · Google Antigravity 动态主题

灵感致敬 [zanedonkey/gemini-cat](https://github.com/zanedonkey/gemini-cat)（原作 [@eliza_huang](https://x.com/eliza_huang)） · **100% 原创插画、配色与 4 帧左右交替跑步动画** · [English](./README.en.md)

[直接下载 ZIP 安装包 (v1.0.0)](https://github.com/finaljoke/starlight-neko/releases/download/v1.0.0/starlight-neko-theme-plugin.zip) · 一个压缩包同时包含 **深色极光星夜** 与 **浅色初雪水彩** 两套主题。

![Starlight Neko 深色极光星夜与浅色初雪水彩聊天页效果预览](./starlight-neko-preview.jpg)

## 三步安装

需要 Antigravity 桌面 App v2.42.0 或更新版本；网页版不支持此主题。

1. 下载 [starlight-neko-theme-plugin.zip](https://github.com/finaljoke/starlight-neko/releases/download/v1.0.0/starlight-neko-theme-plugin.zip)（也可在 Releases 页面 Assets 下下载）。
2. 将压缩包里的整个 `starlight-neko` 文件夹解压到 `~/.gemini/config/plugins/`。Windows 用户可将 `%USERPROFILE%\.gemini\config\plugins\` 粘贴到资源管理器地址栏。确认打开 `starlight-neko/` 后能直接看到 `plugin.json`。
3. 在 Antigravity 中打开 **Plugins → Installed → Starlight Neko**（旧版侧栏称为 **Customizations**），在 **Themes** 中点击 **Apply** 应用主题。之后可在 **Settings → Appearance → Preset** 随时切换深浅模式或恢复 `Default`。

## 主题亮点

- **双模式配色与语法高亮**（均通过 WCAG AA 对比度检测，含 18 项 Prism 语法高亮）：
  - **Dark（极光星夜）**：深空蓝底色 `#0b1020`、卡片 `#151d33`、星光主色 `#85b8ff`、代码青色 `#7ee3db`，正文对比度 `16.29:1`。
  - **Light（初雪水彩）**：暖象牙水彩纸 `#f8f7f3`、卡片 `#fdfdfa`、靛蓝主色 `#4154c9`、代码青色 `#1b6f78`，正文对比度 `13.85:1`。
- **原创 4 帧左右交替奔跑 Q 版小猫 + 星伴**：
  - 24 秒无缝循环：待机眨眼 → 向左奔跑 → 跳跃（雪尘粒子） → 向右奔跑 → 坐姿敲发光小笔记本（漂浮星芒与爱心） → 返回待机。
  - **完整 4 帧对侧摆臂跑步循环**（`run_L_stride` → `run_L_pass` → `run_R_stride` → `run_R_pass`）：包含左右手臂反向摆动、屈膝过渡收臂、前后腿遮挡反转以及统一的远腿冷调景深阴影，全部保持一致的顺滑星空连衣裙与光滑白边靴口。
- **响应式分层 SVG 动态壁纸**（`home`、`chat`、`chatColumn`）：
  - 多频闪烁星光、缓落雪粒、微风轻摇的松枝/冬花/浆果/极光与淡彩水彩边框，以及自动定位的暖金色脉动串灯光晕。
  - 超宽屏（`14/9`）保持边缘比例不缩放失真，窄屏（`max-width: 1299px` / `max-aspect-ratio: 5/4`）自动启用边缘柔和渐隐遮罩。
  - 完整支持 `@media (prefers-reduced-motion: reduce)` 无障碍减少动态效果设置。

## 本地开发与构建

仅需 **Python 3 标准库**（无需额外依赖），在仓库根目录运行：

```bash
# 校验配色对比度、XML 与体积限制，重新生成插件目录与 ZIP 安装包
python3 dev/build_theme.py

# 构建并同时原位更新当前用户的 ~/.gemini/config/plugins/starlight-neko/
python3 dev/build_theme.py --install

# 渲染双模式预览图（需本机安装 ImageMagick 与 Pillow）
python3 dev/render_qa.py
```

分层素材位于 `dev/layers/`，打包输出位于 `starlight-neko/` 和 `starlight-neko-theme-plugin.zip`。
