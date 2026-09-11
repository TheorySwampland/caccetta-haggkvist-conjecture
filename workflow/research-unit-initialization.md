# Research Unit Initialization

## 核心步骤

设计 research unit 的启动模板，步骤如下：

1. 创建该 unit 的根目录 `unit_root` = `research/<unit>/`。

2. 确定研究对象和动机、范围和权限、目标等等。

3. 创建唯一入口文档 `ENTRY.md`：

    * 以 `template/ENTRY.*.md` 为模板保存为 `unit_root/ENTRY.md`。
    * 填写模板中需要实例化的字段，按需填写选填章节，其余通用章节同模板保持一致。
    * 可链接其它文档，但应该避免吞并其它文档的职责。

4. 准备启动所必需的输入与文档：

    * 如果有输入，保存到路径 `unit_root/input/`，并根据需要在 `unit_root/input/README.md` 中标注例如权威性、可信度、来源等等。
    * 根据需要创建其它文档，例如：复制 `lesson/LESSON.md`，规定术语表 `TERMINOLOGY.md` 等等。

    这些文档一旦创建，应该尽可能保持职责独立。

## 完成要求

启动模板的完成要求如下：

* 启动新的 Codex 任务时只需给出类似下述提示词即可：

    > Start the exploration task for research unit `unit_root`. Read the unit's root entry document `ENTRY.md` in full. Proceed and commit in natural batches. When committing, account for any concurrent tasks.

* 该 unit 应该尽可能独立，这样方可保证并行的 unit 之间不会互相干扰。

## 设计经验

以下经验仅供参考。

* 不要太限制 exploration task 发挥空间，保持灵活性。例如：固定问题和边界，不固定研究路线；固定启动入口，不固定架构。

* 输入不必被当作 source of truth。

* unit 独立不等于复制全部历史材料。例如：需要独立复用的本地输入应闭合必要依赖；远端输入可以保留精确地址，由 exploration task 决定读取方式。

* 每个文档应有独立职责，尽可能避免重叠。

* 每个文档应保持干净。例如：从旧的 unit 设计新的 unit 时，应避免包含历史痕迹。

* 没有人类许可时，必须禁止 web search，以保持 exploration task 的独立性。

* 如果创建术语表 `TERMINOLOGY.md`，优先级如下：

    1. 标准学术术语。
    2. 人类提供的权威用语。
    3. 输入中已有的术语。

    避免无来源的自造术语。

## 循环

**反复迭代**，直到该 unit 的启动模板满足 `## 完成要求`。要求达成后，独立提交 `unit_root`。
