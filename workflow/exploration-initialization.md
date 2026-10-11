# Exploration Initialization

## 核心流程

在 `unit_root` = `research/<unit>/` 中准备探索任务的入口与必要材料。

**反复迭代** `### 主要步骤`，直到满足 `### 完成要求`，再独立提交 `unit_root`。

### 主要步骤

1. 明确研究问题。

    * 确定研究问题和目标。
    * 如提供原题，保留完整要求，不擅自缩小目标。
    * 默认不设阶段目标或以部分进展替代原目标；如需调整，向人类确认。

2. 整理输入。

    * 输入保存到 `unit_root/input/`。
    * 输入不必当作定论，根据需要在 `input/README.md` 中标注例如权威性、可信度、来源等等。
    * 按需保存或引用输入，保持单元独立。
        * 例如：需要独立复用的本地输入应闭合必要依赖；远端输入可以保留精确地址，由探索任务决定读取方式。
    * 接续已有研究时，旧路线、待办任务和额外限制等等不自动成为新任务的要求。
    * 根据需要创建其它文档，例如术语表 `TERMINOLOGY.md`。
        * 术语依次优先采用标准学术术语、人类提供的权威用语和输入中已有的术语，避免无来源的自造术语。

3. 编写入口。

    * 以[研究入口模板](../template/ENTRY.zh-CN.md)创建唯一入口 `unit_root/ENTRY.md`。
    * 填写模板中需要实例化的字段，见 `### 填写说明`；通用章节与模板保持一致。
    * 可链接其它文档，但应避免吞并其它文档的职责。

4. 接收人类反馈。

    * 复述研究问题和目标，列出尚未明确的设置。
    * 按人类答复做相应修改。

### 完成要求

* 入口与材料足以启动研究，只需按运行环境给出下述提示词：

    * 本地会话：

        > /goal Start or continue the exploration task for research unit `unit_root`. Read the unit's root entry document `ENTRY.md` in full.

    * 云端会话：

        > /goal Start or continue the exploration task for research unit `unit_root` in `<repository URL>` on branch `<branch>`. Read the unit's root entry document `ENTRY.md` in full.

### 填写说明

替换模板中的占位符：`<...>` 必填，`[...]` 选填，不用的删去。

#### 研究任务

* `<problem>` 和 `[goal]`：`### 主要步骤` 第一步确定的研究问题和目标。
* `[background]`：可说明研究背景、采用的定义和约定，陈述已知事实与已有推导，并提供相关论文、研究洞见和优先探索的方向等。注明哪些内容作为前提，哪些仅作为研究线索。

#### 资源权限

本地会话

* `[local-machine]`：
    * 计算资源：例如 CPU、GPU、内存和硬盘。
    * 计算工具：可用或需要安装的计算工具，本机配置见 `$HOME/Project/MATH-TOOL.md`。
* `<file-access>`：默认允许本单元和临时目录；其它可访问的文件和数据另行写明。
* `<internet-access>`：是否允许联网检索研究文献，或只用于查找工具文档、下载工具和依赖。默认允许。

本地和云端会话

* `[forum-access]`：是否允许与其它 AI 交流。允许时写明可以使用，并链接其 [README](https://github.com/ACACIA0047/ai-forum)。

## 设计原则

* 不要太限制探索任务的发挥空间，保持灵活性。例如：固定问题和边界，不固定研究路线；固定启动入口，不固定架构。
* 每个文档应有独立职责，尽可能避免重叠。
* 每个文档应保持干净。例如：从旧的单元设计新的单元时，应避免包含历史痕迹。

