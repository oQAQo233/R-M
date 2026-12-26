# R&M

在 Obsidian 中选择「打开本地仓库」，选择本项目下的 **Vault** 文件夹，打开 **00 首页/首页.md**。使用核心插件 Bases。若要通过 Templates 插入模板，将本仓库的模板目录设为 99 模板。也可以直接复制模板。

## 先从问题开始

- R 的知识索引按问题组织。打开「深度限制能控制计算成本吗」，尝试自测，再通过 source 查看 MA_debate 源码依据。读书笔记也可以直接引用外部来源。
- 02 记录库按项目保留工作证据。最近工作按文件修改时间排序，接续位置以概览的 handoff 为准。
- 01 记忆库中，全局目录使用 scope 为 global，项目目录使用 scope 为项目名。打开候选核对来源和适用条件，明确确认后才设为 active。替代旧记忆时将其标为 superseded 并链接新卡。
- 待我处理收集 pending、explain、revision。反馈写在「我的反馈」。采纳和驳回使用 accepted、rejected。采纳不代表授权执行。
- 在 02 记录库/项目名 下添加项目时，参照 R&M 的项目概览，使用唯一标题，handoff 指向同项目的正式工作卡。正文与属性使用唯一文件名双链，属性中的双链加双引号。示例用布尔值 example: true。

## 接续与检查

在本项目的新 Codex 对话中显式使用 `$research-collaboration 接续 MA_debate，只分析现状`。若当前会话尚未发现 Skill，可直接要求按 .agents/skills/research-collaboration/SKILL.md 操作。其他项目不会自动加载本项目 Skill。

在已调用的 Skill 内，重要方法选择会触发[调研与应用流程](.agents/skills/research-collaboration/references/research.md)。外部检索由当前智能体使用可用工具完成。可用下面的任务检查一次回答。

> $research-collaboration 调研 LongMemEval 是否支持 R&M 的两级记忆目录。核对原文，对照 ram.py 提出最小验证方案，只讨论。

检查回答能否指出论文能支持的评估维度、目录选择还缺什么证据，以及怎样对照测试。讨论期间不改文件。写入授权独立于调研，多个来源可随论断放在正文，保留原有 source 字段。

[分级记忆流程](.agents/skills/research-collaboration/references/memory.md)处理经验归纳、例外与冲突。可用以下假设场景检查行为。

> $research-collaboration 假设全局偏好中文，项目要求对外文档用英文。两条反馈都转述同一次成本超支。内部讨论和对外文档分别用什么语言？能否直接激活全局成本规则？只分析。

预期内部中文、对外英文。同一事件的转述不能当作独立证据，未经确认不能启用规则。若两条规则对同一份文档提出互斥要求且没有明确例外，应指出冲突。

只读命令依赖 Python 3.10+ 和 PyYAML 6。以下是本机验证过的 PowerShell 调用，在 R&M 根目录执行。

```powershell
$python = 'C:/ProgramData/anaconda3/python.exe'
& $python ram.py context 'MA_debate'
& $python ram.py search '深度'
& $python ram.py check
& $python -m unittest -v
```

context 提供概览、交接、待处理记录和匹配范围的 active 记忆。判断任务相关性时仍需阅读适用条件。search 搜全部正式笔记，包括未生效记忆。check 检查本项目约定的属性、交接和笔记双链，遇到首个问题停止。它不验证外部链接、附件、研究结论或语义冲突。

## 数据边界

个人记忆、工作记录和知识笔记默认由 .gitignore 排除，另行备份整个 Vault。首页、模板与程序可由 Git 管理。空仓库克隆不会包含个人试点数据。没有后台监听、自动同步或自动激活记忆。MA_debate 的文件链接依赖本机路径。
