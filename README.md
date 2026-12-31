# 学校校徽视频 Skill

让一座校园，逐笔画出自己的校徽。

先看屋檐、台阶或桥拱。光标沿着景物的边缘走过，留下第一笔。画面切到下一处实景，上一笔仍停在原处。最后，校门上的题字逐字落入徽章，校训在下方出现。

![云汀学堂动画演示](references/demo.gif)

*上图为虚构的「云汀学堂」几何演示，用来展示描线、换景和落字。实际制作会查找目标学校的官网实景。*

## 从一个校名开始

将本仓库安装到支持 `SKILL.md` 的智能体。以 Codex 为例，在目标目录尚不存在时运行以下命令。

```sh
git clone https://github.com/qjaker45-stack/school-emblem-video.git "$HOME/.codex/skills/school-emblem-video"
```

打开新会话，输入 `$school-emblem-video 江南大学`。如果客户端支持按描述自动选择技能，也可以直接输入「江南大学」。已有同名技能时，请先检查本地定制内容。

智能体需要网页检索、图片查看、本地文件和命令执行能力。它会核对校徽和校训，筛选校方实景，拆分轮廓、匹配照片、制作动画并检查导出结果。遇到同名学校或关键素材缺失时，可能需要补充信息。

## 先试跑动画

从仓库根目录进入模板。建议使用 Node.js 22、npm 和可用的中文字体。首次渲染可能需要下载浏览器。

```sh
cd assets/remotion
npm ci
npm run check
npm run render
```

生成的静音视频位于 `assets/remotion/output/film.mp4`。运行 `npm run studio` 可以逐帧预览。示例无需学校素材，渲染命令只读取当前工程。制作真实学校的视频时，由智能体在独立项目中准备图片、路径、字形和时间线。

## 工作流与工具

在视频项目的 Python 虚拟环境中，使用 Python 3.11 或更新版本，运行 `python -m pip install -r requirements.txt`，其中请将文件名替换为本仓库的实际文件路径。

| 步骤 | 入口 | 作用 |
| --- | --- | --- |
| 取材 | [collect.py](scripts/collect.py) | 索引已核实的官网页面，按编号保存图片并记录来源 |
| 初选 | [match.py](scripts/match.py) | 比较真实边缘和目标折线，按误差、倍率和角度排序 |
| 精调 | [align.py](scripts/align.py) | 用锚点拟合照片位置，检查误差及覆盖范围 |
| 动画 | [plan.ts](assets/remotion/src/plan.ts) | 设定固定路径、照片变换、校门字位和校训 |
| 验收 | [verify.py](scripts/verify.py) | 解码成片，抽查每条已完成白线在后续帧的位置 |

详细阅读 [技能入口](SKILL.md) · [取材和脚本示例](references/tools.md) · [江南大学分镜与迁移指南](references/production.md)。

## 许可与素材

本仓库的原创代码和文档采用 [MIT 许可证](LICENSE)。允许商用和修改，分发时请保留版权及许可声明。第三方依赖按各自条款使用，包括 [Remotion](https://www.remotion.dev/license)。

仓库未附带江南大学校徽图稿、校园照片、原片或配乐。制作与发布具体作品前，请核实校方标识规范和素材授权。
