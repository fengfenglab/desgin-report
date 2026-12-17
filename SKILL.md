---
name: design-report-web
description: >-
  【方案汇报网页 / 汇报网页】把室内/建筑设计方案（WPS/PowerPoint 导出的 PDF、PPTX，或「平面图 + 意向图 + 概念」）一键做成手机优先、微信内可竖屏上滑翻页、电脑自动切换横版的客户汇报网页；支持四套高级视觉主题（wabi 侘寂木质 / zen 新中式禅意 / mono 黑白极简 / french 法式杂志）、平面图编号与角标定位、多端不裁切验收、本地预览、单文件双击版与临时/长期托管。当用户说「用汇报网页」「方案汇报网页」「把方案PPT/PDF做成汇报网页」「做手机汇报网页」时使用。
---

# 方案汇报网页（手机优先 + 四套主题）

本仓库是室内设计方案汇报网页生成器本体（兼容 **Windows / macOS / Linux**，详见根目录 `README.md`）。智能体按本 skill 执行，**全程替设计师在后台运行脚本，不要让零代码设计师自己去敲黑框命令行**。

---

## 一、快速安装（给使用者）

| 平台 | 怎么装（推荐直接复制一句话给 AI） |
|------|--------|
| **Antigravity** | 新建对话，直接发送：`帮我把 https://github.com/fengfenglab/desgin-report 安装到我的本地全局 skills 目录，技能名叫 汇报网页` |
| **Codex** | 新建对话，直接发送：`帮我把 https://github.com/fengfenglab/desgin-report 安装到我的本地 skills 目录，技能名叫 汇报网页`，并确认已安装 Python 3 依赖 |
| **Cursor** | clone 本仓；把本文件复制到 `.cursor/skills/design-report-web/SKILL.md`，或直接用 Cursor 打开本仓 |
| **WorkBuddy / 其他** | 导入本仓库或 `SKILL.md`，工作目录指向本仓根目录 |
| **ChatGPT 网页版** | **不能直接跑本地脚本**，仅可把本文件 + README 当操作说明书，在本地终端执行 |

### 运行依赖（首次使用时由智能体自动检测并安装）
- Python 3.9+：`pip install pillow pymupdf fonttools brotli python-pptx playwright`
- **强烈建议输入格式**：让设计师直接在 **WPS / PowerPoint** 里点「文件 → 导出为 PDF（另存为 PDF）」，再把 PDF 拖给智能体——**完全不需要安装 LibreOffice**！
- 字体与浏览器：内置跨平台兼容层（`tools/_compat.py`），自动适配 Windows / macOS / Linux 系统字体及本机 Chrome / Edge。

---

## 二、核心红线（智能体必须严格遵守）

1. **先复述理解 → 等设计师确认 → 再改版式或文案**：绝不擅自改正式模板骨架、绝不编造项目信息或设计理由。
2. **两种输入处理原则**：
   - **排好的 PDF / PPT（正式汇报）**：原样转换，**文字不改**，只按需翻译英文副标题。
   - **意向图 + 概念（前期沟通）**：先起草汇报文案与页面顺序 → **发给设计师确认** → 再构建。
3. **图片显示铁律（验收必查）**：
   - 封面（`cover`）、章节页（`section`）、结尾背景（`about`）允许 `cover` 裁切铺满；
   - **其他所有内容图（平面、户型分析、意向图、效果图、选品图等）必须完整显示、绝不裁切**（`contain` / 原比例）。
4. **不猜测房间归属**：角标小平面图只在填写了 `room` 时显示；不确定某页属于哪一层/哪个房间时，**直接问设计师**，禁止自动乱猜。
5. **品牌与隐私保护**：
   - 品牌信息只放 `brands/<品牌>/brand.json`（首次使用复制 `brands/default` 改名），模板不写死；
   - **未经客户/设计师明确同意，不得公开托管客户方案**；
   - 对外演示或教学案例必须先脱敏（去除真实客户姓氏、楼盘/小区名、私人电话与微信二维码），且保留原文件不动、生成独立副本。

---

## 三、标准执行流程（智能体在仓库根目录后台执行）

> 设计师只需要「发 PDF / 图片 + 说清主题与品牌」，下面 8 步由智能体自动完成，仅在 **Step 3 预览确认** 与 **Step 7 托管授权** 时停下来请设计师确认。

1. **Step 0 准备代号与品牌**：定英文/拼音项目代号（如 `sample-villa`）；确认使用哪个 `brands/<品牌>`（首次可帮设计师复制 `brands/default` 生成专属品牌配置）。
2. **Step 1 提取（extract）**：
   ```bash
   python tools/extract.py 方案.pdf --project <代号>
   # 若输入为 PPTX 且有导出 PDF：python tools/extract.py 方案.pptx --project <代号> --pdf 方案.pdf
   ```
3. **Step 2 自动套版式（classify）**：
   ```bash
   python tools/classify.py --project <代号>    # 已有 config 不覆盖；重来加 --force
   ```
4. **Step 3 版式预览确认（preview，必做）**：
   ```bash
   python tools/preview.py --project <代号> --serve
   ```
   - 帮设计师打开本地预览页核对每页版式，确认后点击保存（写入 `overrides.json` 和 `pages_confirmed.json`）。
5. **Step 4 精修与换图（overrides）**：
   - 换图原图放 `work/<代号>/media/`，所有手改写进 `work/<代号>/overrides.json`；
   - 平面图编号坐标可让设计师打开构建后的 `index.html?edit` 点图读坐标。
6. **Step 5 构建（build）**：
   - 四套主题：`wabi`（侘寂木质，默认）/ `zen`（新中式禅意）/ `mono`（黑白极简）/ `french`（法式杂志）
   ```bash
   python tools/build.py --project <代号> --lite --theme wabi
   # 高清版去掉 --lite 并指定输出目录：python tools/build.py --project <代号> --theme wabi --out out/<代号>-hd
   ```
7. **Step 6 多端验收（shoot / nocrop）**：
   ```bash
   python tools/shoot.py out/<代号>
   python tools/nocrop.py out/<代号>
   ```
   - 验收标准：无控制台报错、无裂图、无空白页、首屏稳定、内容图零裁切。
8. **Step 7 预览、打包与托管（3 种交付方式按需提供）**：
   - **① 本地预览**：启动本地静态服务 `python -m http.server -d out/<代号> 8080` 并打开浏览器（避免直接双击 `file://` 引发字体 CORS 异常）。
   - **② 单文件双击版 / 压缩包**：`python tools/inline.py out/<代号> out/<代号>-单文件.html`（≤15MB 适合微信离线发送；超 25MB 改发 `out/<代号>` 整夹 zip）。
   - **③ 临时在线链接（需设计师明确同意）**：`npx -y flypod out/<代号>`（免费约 10MB / 200 文件限制，**14 天过期**，交付时必须写明到期时间；更新旧站用 `flypod update`，绝不覆盖别人仍在用的站点）。长期正式展示建议托管到 GitHub Pages 或国内对象存储 OSS/CDN。
9. **Step 8 交付回报**：附上链接或压缩包路径 + 2–3 张手机验收截图 + 提醒在微信里点开测试 + 写明取舍与临时链接到期时间。

---

## 四、起步示例工程（零素材也能先跑通）

当设计师只是想先看效果、暂时没有方案 PDF 时，直接运行示例工程：
```bash
python tools/make_sample.py
python tools/build.py --project formal-template --lite --theme wabi --out out/formal-template-wabi --skip-preview-check
```
> 提醒：`formal-template` 全部为虚拟示例数据（带「示例数据」标签），正式发客户前必须替换为真实图纸并删掉 `badge` 与「示例：」文案。
