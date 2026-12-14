# 参与 CutSheet 开发

## 报告问题

请附上操作系统、Python 版本、执行的命令、预期结果和实际输出。用最小的虚构清单复现问题。涉及剪辑判断时，说明目标时长、你希望保留的镜头和实际生成的安排。无需提交视频、照片、录音、密钥或个人路径。

## 提交改动

1. 从仓库根目录运行下面的命令建立基线。只需要 Python 3.9+，Windows 上可以使用 `py -3`。
2. 每次改动聚焦一个问题。修复校验错误时，在 `test_cutcheck.py` 添加能重现它的输入，并覆盖相应的有效边界。调整 JSON 约定时，同步更新 [格式说明](skills/cutsheet/references/format.md)。
3. 保持 `skills/cutsheet/` 可以单独复制使用。校验逻辑在 `skills/cutsheet/scripts/cutcheck.py`，根目录的同名文件只负责转发。新增功能请保持标准库可运行。
4. 再次运行测试。提交 PR 时写明改动原因、验证命令及结果，以及已有剪辑单是否受影响。

```sh
python3 -m unittest discover -v
python3 cutcheck.py examples/night-walk.json
python3 cutcheck.py examples/night-walk-12s.json
python3 cutcheck.py --markdown examples/night-walk-12s.json
```

## 手工检查 Skill

在空项目中复制安装 Skill，运行 [README 的示例提示词](README.md#可直接试用的提示词)。检查总长是否为 12000 毫秒、是否只引用给定素材、旁白是否跨过切点、两种输出的镜头顺序和时间是否一致。未核实的取段应进入 `checks`，不能出现猜测的源片时间。

再试一次只要求审查已有 JSON 的请求。检查是否报告问题并保留输入。自动测试覆盖格式和工具行为，剪辑效果仍需人工评估。

## Contributing in English

Use a minimal fictional example. Include the command, OS, Python version, expected behavior and observed output. Keep the skill folder self-contained and use the standard library. Add regression tests and run the commands above. For prompt changes, try the [sample brief](README.en.md#use-in-codex) in a fresh project. Compare the JSON and Markdown timings and check that the skill flags unverified trims. Describe any compatibility changes in your pull request.
