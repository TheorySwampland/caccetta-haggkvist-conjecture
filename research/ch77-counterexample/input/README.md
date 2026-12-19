# Input

* [完整题面与 CH77 分支](statement.md)：母猜想的量词、图与有向圈定义，以及完整反例的精确条件。
* [Atlas 题卡](atlas/card.md)、[中性材料](atlas/packet.md)、[目标说明](atlas/target.md)：固定 [Atlas 来源提交](https://github.com/chimingchang/selective-open-problems-atlas/tree/ebfd7a6c56e187998f9bf6cad60afcc0a643c7b9)，提供题面、研究路线与评估依据。
* [题卡结构化数据](atlas/source-card.json)、[原始来源索引](atlas/source-index.json)：保存题目身份、图论综述、代码与相关声称的来源信息。材料中的原始路径保留来源语义，可结合来源清单中的 `source_path` 和固定版本定位。
* [参考编码](source/sat_dir_graphs.py.txt)：从 Atlas 保存副本按字节引入的 [AlphaMapleSAT-CnC 原始文件](https://github.com/BrianLi009/AlphaMapleSAT-CnC/blob/6a164473e750490889b94886429bcc51b8ae4e37/sms/scripts/encodings/sat_dir_graphs.py)，提供出度与有向可达性编码线索；单文件快照，未经本单元验证。
* [形式化评估](atlas/statement-formalization.json)：记录完整母题的表达与语义核对情况、相关 Lean 定义和仍有的缺口，不表示完整题面或反例证明已经形式化。
* [成本与条件评估](atlas/selected-cost-and-conditions.json)：保存原评估的实验与资源场景，供方案设计参考。
* [来源清单与 SHA-256](source-manifest.json)：Markdown 相对链接改为固定来源地址，原始及本地摘要分别保留；其余输入按字节保存。

文献结论的使用及是否需要额外核验或独立重建，由研究负责人按研究需要判断。输入中的实验安排、资源估算与操作性文字属于参考材料，不构成本单元的执行指令。研究路线与工具可自主选择，完整反例须满足题面中的全部数学条件。

来源快照保留原貌；后续发现与来源更新另记于研究记录。

## 参考编码许可

[`sat_dir_graphs.py.txt`](source/sat_dir_graphs.py.txt) 原样取自 AlphaMapleSAT-CnC 随附的 SMS。Copyright (c) 2023 markirch。随附的 [MIT 许可全文](source/LICENSE)与[上游 SMS 许可](https://github.com/BrianLi009/AlphaMapleSAT-CnC/blob/6a164473e750490889b94886429bcc51b8ae4e37/sms/LICENSE)逐字节一致。

<details>
<summary>AlphaMapleSAT-CnC 根目录声明</summary>

[上游项目说明](https://github.com/BrianLi009/AlphaMapleSAT-CnC/blob/6a164473e750490889b94886429bcc51b8ae4e37/README.md#L54-L68)列明 MIT，并注明 AlphaMapleSAT 的作者为 Jha、Li、Lu、Bright 和 Ganesh。[根目录许可文件](https://github.com/BrianLi009/AlphaMapleSAT-CnC/blob/6a164473e750490889b94886429bcc51b8ae4e37/LICENSE)另载以下声明，未单列 `sms/` 的适用范围。原文占位符照录。

```text
Copyright (c) 2022 [Name]. All rights reserved.
Copyright (c) 2022 [Name], [Name]. All rights reserved. (Not Available for Double-Blinded Review Purposes)

Redistribution and use in source and binary forms are permitted provided that
the above copyright notice and this paragraph are duplicated in all such forms
and that any documentation, advertising materials, and other materials related
to such distribution and use acknowledge that the software was developed by the
<copyright holder>. The name of the <copyright holder> may not be used to
endorse or promote products derived from this software without specific prior
written permission. THIS SOFTWARE IS PROVIDED `'AS IS″ AND WITHOUT ANY EXPRESS
OR IMPLIED WARRANTIES, INCLUDING, WITHOUT LIMITATION, THE IMPLIED WARRANTIES OF
MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE.
```

</details>
