<h1 align="center"><img src="docs/assets/cutsheet.jpg" alt="CutSheet" width="100%"></h1>

<p align="center">
  <a href="README.en.md">English</a> &nbsp; · &nbsp;
  <a href="https://github.com/lanlan-blue/cutsheet-skill/releases/latest/download/cutsheet.zip"><strong>下载 Codex Skill</strong></a> &nbsp; · &nbsp;
  <a href="https://github.com/lanlan-blue/cutsheet-skill/archive/refs/heads/main.zip">下载完整仓库</a> &nbsp; · &nbsp;
  <a href="https://github.com/lanlan-blue/cutsheet-skill/releases/latest">版本说明</a>
</p>

**用一句话和一份素材清单，排出每一秒怎么剪。** CutSheet 是一个 Codex Skill，帮你安排画面、旁白和声音，交付可编辑的 Markdown 剪辑单和可校验的 JSON 时间线。无需上传原片。

[安装到 Codex](#在-codex-中使用) · [复制提示词](#可直接试用的提示词) · [用 Python 试跑](#试跑) · [JSON 格式](skills/cutsheet/references/format.md)

## 一段站台视频，一张街灯照片，怎么剪出 12 秒？

> 把《末班车之后》从 15 秒改成 12 秒，保留三个镜头。让观众先听见「末班车走了」，再看见街灯。片名留到最后。

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/assets/night-walk-zh.png">
  <img src="docs/assets/night-walk-zh.gif" alt="末班车之后的剪辑计划。第 3 秒旁白进入，第 3.5 秒切到街灯，第 8.5 秒淡入片名，第 12 秒结束。" width="100%">
</picture>

[对照 15 秒原版](examples/night-walk.md) · [查看 12 秒剪辑单](examples/night-walk-12s.md) · [查看原始 JSON](examples/night-walk-12s.json) · [静态时间线](docs/assets/night-walk-zh.png)

旁白在第 **3 秒** 开始，画面在第 **3.5 秒** 才切走。声音先行半秒，把站台和街道连在一起。

<details>
<summary>展开逐镜画面与声音安排</summary>

| 成片时间 | 画面 | 声音 |
| --- | --- | --- |
| 0–3.5 秒 | 站台远景 | 切画面前半秒开始说「末班车走了。」 |
| 3.5–8.5 秒 | 切到街灯照片，缓慢推近 | 接完上句，停一拍，再说「还好，街灯陪我走。」 |
| 8.5–12 秒 | 停止推近，淡入片名 | 环境声淡出至静音 |

</details>

示例素材完全虚构。上图按 JSON 的切点绘制，仅演示剪辑计划。CutSheet 不渲染或上传视频。

## 在 Codex 中使用

**临时试用**时，在仓库根目录打开 Codex，让它读取 [skills/cutsheet/SKILL.md](skills/cutsheet/SKILL.md) 并按下方示例工作，无需修改配置。

**安装到单个项目**时，下载 [`cutsheet.zip`](https://github.com/lanlan-blue/cutsheet-skill/releases/latest/download/cutsheet.zip)，放到项目根目录，按操作系统选择下面的命令。已有同名目录时请先检查版本。

macOS / Linux

```sh
mkdir -p .agents/skills
unzip -n cutsheet.zip -d .agents/skills
```

Windows PowerShell

```powershell
Expand-Archive -LiteralPath .\cutsheet.zip -DestinationPath .\.agents\skills
```

安装后检查 `.agents/skills/cutsheet/SKILL.md`。ZIP 已含 `cutsheet/` 这一层，解压目标选 `skills/` 即可。在 Codex 中打开这个项目并使用下方提示词。

<details>
<summary>从完整仓库安装，或在所有项目里使用</summary>

把整个 `skills/cutsheet` 目录复制到一个[Codex 技能目录](https://developers.openai.com/codex/skills/)。目标已有同名目录时先检查版本，避免直接覆盖。

| 使用范围 | 复制后应有的文件 |
| --- | --- |
| 仅当前项目 | `<项目根目录>/.agents/skills/cutsheet/SKILL.md` |
| 个人所有项目 | `~/.agents/skills/cutsheet/SKILL.md`，Windows 用户目录为 `%USERPROFILE%` |

例如，在 macOS 或 Linux 上从仓库根目录执行以下命令即可安装到个人目录。

```sh
mkdir -p "$HOME/.agents/skills"
test ! -e "$HOME/.agents/skills/cutsheet" && cp -R skills/cutsheet "$HOME/.agents/skills/"
```

</details>

在 Codex 中输入 `$cutsheet` 调用。如果没有出现，确认 `SKILL.md` 与 `scripts/`、`references/` 在同一级目录后重启 Codex。卸载时移除复制过去的 `cutsheet` 目录即可。

### 可直接试用的提示词

```text
$cutsheet 请做一版 12 秒、3 个镜头的《末班车之后》，从错过末班车讲到决定走回家。
只用以下虚构清单，不读取其他素材。
- platform 是 9 秒站台视频，实际取段未核实。
- street 是一张街灯照片。
让旁白跨过第一次切镜，结尾在照片上出片名，不加配乐。
另存为 output/walk.json 和 output/walk.md。运行校验器并列出待确认的剪辑决定。
```

换成自己的故事时，给出素材 ID、类型、已知时长、目标时长和声音限制即可。未核实的取段放进 `checks`。提交公开问题时请用虚构 ID 和脱敏描述，避免分享私人素材、绝对路径和未公开文案。

## 试跑

使用 Python 3.9+ 即可离线校验，无需安装第三方包或调用模型。[下载完整仓库](https://github.com/lanlan-blue/cutsheet-skill/archive/refs/heads/main.zip) 并解压，进入仓库根目录。Windows 上可用 `py -3` 代替 `python3`。无需先安装 Skill。

1. 验证 15 秒原版《末班车之后》。

   ```bash
   python3 cutcheck.py examples/night-walk.json
   ```

   预期输出为 `OK: 3 shots, 15000 ms`。

2. 查看用同一组虚构素材改写的 [12 秒版](examples/night-walk-12s.json)。它保留了原版的 `assets`，调整了 3 个镜头的起止时间、旁白和待确认事项，将 `duration_ms` 设为 `12000`，另存为 `examples/night-walk-12s.json`。自己练习时请另存副本，不覆盖原版。

3. 验证 12 秒新版。

   ```bash
   python3 cutcheck.py examples/night-walk-12s.json
   ```

   预期输出为 `OK: 3 shots, 12000 ms`。

验证通过只代表时间线结构合规，实际取段和声音衔接仍需人工确认。

## 校验和导出

在仓库根目录运行以下命令，可把已通过校验的 JSON 导出为表格和待确认清单。

```sh
python3 cutcheck.py --markdown examples/night-walk-12s.json
```

默认在终端预览。加 `--lang zh` 使用中文表头，加 `--output` 保存为新的 UTF-8 文件。先创建目标文件夹。已有同名文件时请换一个文件名。避免用 `>` 重定向到已有文件，Shell 会在校验前清空文件。

```sh
python3 cutcheck.py --markdown examples/night-walk-12s.json --lang zh --output my-walk.md
```

如果按上方 ZIP 步骤安装，运行示例提示词后，可在项目根目录复核生成的 JSON，并另存一份 Markdown 用于比对。

```sh
python3 .agents/skills/cutsheet/scripts/cutcheck.py output/walk.json
python3 .agents/skills/cutsheet/scripts/cutcheck.py --markdown output/walk.json --lang zh --output output/walk-review.md
```

| 退出码 | 含义与处理 |
| --- | --- |
| `0` | 校验通过，输出摘要或 Markdown |
| `1` | 计划结构有误。按从 1 开始的镜头编号修正字段或时间 |
| `2` | 参数、文件读写或 JSON 解析失败。检查路径、输出文件是否已存在、UTF-8 编码、语法和重复键 |

例如 `shot 2: gap at 3500 ms, got 3600 ms` 表示第 2 镜晚了 100 毫秒。核对剪辑意图后，把它的开始时间改回 3500，或相应调整前一镜的结束时间。

时间用整数毫秒，区间左闭右开。每镜都要写画面和声音，刻意静音也要注明。只有实际核实视频取段后才成对填写 `source_in_ms` 和 `source_out_ms`。当前格式描述单条连续画面轨、原速取段，声音用文字提示。见[字段规则和带源片时间的完整示例](skills/cutsheet/references/format.md)。工具无法判断画面内容、素材授权或剪辑效果。

## 参与开发

运行 `python3 -m unittest discover -v`。欢迎提交可复现的问题或改进，详见[贡献指南](CONTRIBUTING.md)。代码及虚构样例采用 [MIT 许可证](LICENSE)。
