# City Arc Film Skill — 「城市弧度」AI 宣传片全自动制片 Skill

> 用一条像素级锁死的底部大圆弧，把任意一座城市的山海、古韵、烟火、美食与现代天际线串成 19 秒电影级「致敬 Claude 宣传片」大片。

An end-to-end **Agent Skill** (compatible with **Google Antigravity**, **Claude Code**, **Cursor**, **Codex**, and standalone Python CLI) for producing viral Claude-style **City Arc Match-Cut Films（城市弧度宣传片）** — from master arc blueprint generation, 18-shot 2K keyframe review boards, locked-camera AI micro-motion video automation, audio beat snapping, to one-click 1080p 16:9 + 9:16 Douyin cinema export.

---

## 实战成品预览（以「中国 · 宁波」为例）

### 1. 18 镜视觉总览板（含纤细宋体地名与东方行楷片尾）
![宁波 18 镜视觉总览板](./assets/ningbo_review_board.jpg)

### 2. 像素级标准圆弧质检（红线 = 18 镜统一底部大圆弧）
![宁波 18 镜标准弧线吻合度质检](./assets/ningbo_arc_check.jpg)

### 3. 片尾高光定版（支持 A/B/C/D 四套字体自由切换 + 朱红印章）
![片尾定版：中国·宁波 + 书藏古今 港通天下 + 甬城红印](./assets/ningbo_ending_sample.jpg)

---

## 核心亮点

- **弧线先于生图（Zero Post-Alignment Struggle）**：内置零依赖脚本生成 `1920×1080` 标准圆弧构图底图（`cx=960, cy=1800, R=1280`），生图阶段即死锁构图，18/18 镜硬切丝滑零跳动。
- **全流程极低点数实战方案**：附完整 Google Flow（Google AI Pro 会员）自动化指南——`Nano Banana 3` 原生 2K 生图 **0 点数**，`Omni 1.2 Flash` 首帧 3 秒微动态视频仅 **9 点数/镜**，全片 18 段真·AI 视频总计仅耗约 **168 点**。
- **甲方级双审片节点**：先自动生成 3×6 一审总览板 + 红线弧度质检板 + 片尾 4 字体对比板（极简纤黑 / 东方行楷 / 人文魏碑 / 极细雅宋），画面与字体 100% 拍板后再跑视频。
- **毫秒级节拍吸附 + 电影级三版齐发**：内置音频频谱通量重拍检测，一次合成同步导出：
  1. `master_1080p.mp4` — 16:9 横屏 1080p 电影母版（带混音配乐）
  2. `douyin_9x16.mp4` — 9:16 抖音竖屏高级电影画框版（保留完整无损 16:9 宽弧线 + 香槟金画框留白）
  3. `master_1080p_nosound.mp4` — 16:9 纯净无声母版（方便抖音直接一键套用挑战赛「同款音频」）

---

## 工作流一览

```mermaid
flowchart LR
    A["1. 生成标准圆弧底图<br/>make_guides.py"] --> B["2. 规划 5 乐章 18 镜<br/>storyboard.json"]
    B --> C["3. 批量出 18 张 2K 关键帧<br/>Nano Banana 3 / Flux / 即梦"]
    C --> D["4. 一审总览与弧线质检<br/>make_review_board.py"]
    D --> E["5. 锁机位微动态视频 I2V<br/>Omni 1.2 Flash / Veo / 可灵"]
    E --> F["6. 音频重拍吸附<br/>snap_beats.py"]
    F --> G["7. 1080p + 9:16 三版成片<br/>compose_film.py"]
```

---

## 快速安装（作为 Agent Skill 使用）

### 方式一：Google Antigravity（全局生效）
```bash
git clone https://github.com/liaoxing0220-crypto/city-arc-film-skill.git /tmp/city-arc-film-skill
cp -r /tmp/city-arc-film-skill/skills/city-arc-film ~/.gemini/config/skills/city-arc-film
```

### 方式二：项目级 Workspace Skill（Antigravity / Claude Code / Codex 通用）
将仓库中的 `skills/city-arc-film` 复制到你的项目 `.agents/skills/`（或 `.claude/skills/`）目录下即可。

### 方式三：使用 `skills` CLI 一键安装
```bash
npx skills add liaoxing0220-crypto/city-arc-film-skill
```

安装完成后，只需直接对你的 AI Agent 说：
> 「用 `city-arc-film` 技能，帮我做一支 19 秒的【成都 / 杭州 / 苏州 / 厦门 / 青岛】城市弧度宣传片，我只负责审片提修改意见！」

---

## 独立命令行使用（无需 Agent 也可运行）

```bash
# 1. 创建 Python 依赖环境（imageio-ffmpeg 内置 FFmpeg，无需额外装系统 FFmpeg）
uv venv .venv
uv pip install --python .venv/bin/python pillow numpy imageio-ffmpeg

# 2. 生成 16:9 标准圆弧构图底图与红色透明质检标尺
.venv/bin/python skills/city-arc-film/scripts/make_guides.py --out-dir ./my-city/guide

# 3. 放入 18 张关键帧 (keyframes/shot_01.png .. shot_18.png) 与 storyboard.json 后，生成一审板与 4 套片尾字体对比板
.venv/bin/python skills/city-arc-film/scripts/make_review_board.py --project-dir ./my-city --ending-style B

# 4. 对目标 BGM 做毫秒级重拍检测，生成 18 镜切点时长数组
.venv/bin/python skills/city-arc-film/scripts/snap_beats.py ./my-city/audio/bgm.wav --out ./my-city/audio/timings.json

# 5. 放入 18 段微动态视频 (videos/shot_01.mp4 .. shot_18.mp4)，一键压制 16:9 母版 + 9:16 抖音竖屏画框版 + 纯净无声版
.venv/bin/python skills/city-arc-film/scripts/compose_film.py \
  --project-dir ./my-city \
  --ending-style B \
  --audio ./my-city/audio/bgm.wav \
  --timings ./my-city/audio/timings.json
```

---

## 仓库目录结构

```text
city-arc-film-skill/
├── README.md
├── LICENSE
├── assets/                                  # 宁波实战效果展示图
│   ├── ningbo_review_board.jpg
│   ├── ningbo_arc_check.jpg
│   └── ningbo_ending_sample.jpg
└── skills/
    └── city-arc-film/
        ├── SKILL.md                         # Agent Skill 核心运行规范
        ├── examples/
        │   └── ningbo-storyboard.json       # 完整 18 镜宁波实战分镜示例
        ├── references/
        │   ├── storyboard-formula.md        # 5 乐章 18 镜城市填表公式、提示词模板与抖音发布技巧
        │   ├── flow-automation.md           # Google Flow (Nano Banana 3 + Omni 1.2 Flash) 省点实战手册
        │   └── typography-and-beats.md      # 圆弧数学公式、A/B/C/D 字体规范与 19.2s 节拍架构
        └── scripts/
            ├── make_guides.py               # 零依赖圆弧构图底图与红线标尺生成器
            ├── font_utils.py                # 跨平台中英文字体自动发现
            ├── make_review_board.py         # 18 镜总览板 + 红线质检板 + 片尾 4 字体对比板
            ├── snap_beats.py                # 音频频谱通量重拍吸附器
            └── compose_film.py              # 1080p 16:9 + 9:16 抖音画框版全自动合成器
```

## License

[MIT](./LICENSE)
