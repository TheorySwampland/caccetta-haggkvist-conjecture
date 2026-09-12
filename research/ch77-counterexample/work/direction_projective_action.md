# 射影直线上的 Möbius 作用图

本记录由 Lacia 于 2026-09-13 为 Owner 整理，研究对象仍是 [ENTRY.md](../ENTRY.md) 中的完整有限反例任务。这里从置换群与 derangement graph 的角度整理 Möbius 作用图：给定有限个变换，直接定义整个有限有向图，再用矩阵积的固定点判据控制实际围长。

本机制在仓库中已有先例：[射影有限动力学记录](direction_trial.md) 已在 $\mathbf P^1(\mathbf F_{13})$ 上使用两个分式线性变换，验证不同像、规则覆盖值、正词固定点与判别式判据，并得到非顶点传递图。当前来源虽然由独立任务重新选出，却不是新的构造机制。最初的关键词重叠检查漏掉了该记录，最终审计发现后补上此归属。本次有用的增量是任意奇素幂与标签数的统一表述，以及后面的真子群范围排除；六顶点对照不构成新的方向证据。更不同的完整图来源仍需取得。

当前结果是完整的构造判据、一个手算可核验的六顶点非顶点传递对照，以及一个有明确前提的子群范围排除。六顶点图满足 CH 的边界，既不是反例，也不作为新的极值纪录。尚未取得这个来源中的竞争性高围长实例，完整的 PSL/PGL 生成情形仍未解决。

## 完整图定义

设 $q\geq 3$ 是奇素幂，令

\[
X=\mathbf P^1(\mathbf F_q)=\mathbf F_q\cup\{\infty\},\qquad
S\subseteq\operatorname{PGL}_2(q),\qquad |S|=r\geq 1.
\]

对每个 $s\in S$，选择一个可逆矩阵代表

\[
M_s=\begin{pmatrix}a_s&b_s\\c_s&d_s\end{pmatrix}.
\]

它作用为 $s(x)=(a_sx+b_s)/(c_sx+d_s)$。分母为零时取值为 $\infty$；若 $c_s\ne0$，则 $s(\infty)=a_s/c_s$，否则 $s(\infty)=\infty$。两个矩阵相差非零标量时代表同一个变换。

完整有向图定义为

\[
D(q,S):\qquad V=X,\qquad E=\{(x,s(x)):x\in X,\ s\in S\}.
\]

这里的边集是集合，相同的有序对只计一次。以下两项保证它没有自环且每行恰有 $r$ 个不同出邻居：

* 每个 $s\in S$ 都没有固定点。
* 每个 $t^{-1}s$，其中 $s,t\in S$ 且 $s\ne t$，都没有固定点。

第二项与任意 $x$ 处的 $s(x)\ne t(x)$ 完全等价。每个 $s$ 又都是置换，所以每个顶点也恰有 $r$ 个不同入邻居：若 $s^{-1}(y)=t^{-1}(y)=x$，就会违反同一行的不同像条件。因此该图有 $n=q+1$ 个顶点，入度和出度均为 $r$。

这个构造使用群的置换作用，图本身不一定顶点传递。对任意 $h\in\operatorname{PGL}_2(q)$，重标记 $x\mapsto h(x)$ 一般把标签集 $S$ 变成 $hSh^{-1}$，没有理由保持原边集。后面的六顶点例子明确不是顶点传递图。

## 出邻域分数覆盖的精确值

沿用本任务的出邻域覆盖方向，定义

\[
\tau(D)=\min\left\{\sum_{v\in X}z_v:
z_v\geq0,\quad\sum_{v\in N_D^+(x)}z_v\geq1\quad(x\in X)\right\}.
\]

在上述两项不同像条件下，$z_v=1/r$ 是可行解。反过来，将全部 $q+1$ 条覆盖约束相加，并使用每列也恰有 $r$ 个 $1$，得到

\[
q+1\leq\sum_x\sum_{v\in N_D^+(x)}z_v
=r\sum_vz_v.
\]

所以

\[
\boxed{\tau(D(q,S))=\frac{q+1}{r}.}
\]

这也给出显式的对偶证明：给每一行对偶权重 $1/r$。此来源中的规则条件把覆盖问题完全算清，但没有通过非均匀权重降低覆盖值。若后来允许标签碰撞，图定义依然有效，以上规则性与覆盖等式都必须重新验证。

## 短圈与矩阵判别式

令

\[
\Delta(M)=\operatorname{tr}(M)^2-4\det(M).
\]

对奇 $q$，$M\in\operatorname{GL}_2(q)$ 所代表的 Möbius 变换没有固定点，当且仅当 $\Delta(M)$ 是 $\mathbf F_q$ 中的非平方元。这里“非平方元”排除零。

证明是二维线性代数：一个射影固定点恰是一个定义在 $\mathbf F_q$ 上的特征直线；可逆的二阶矩阵存在这种直线，当且仅当它的特征多项式在 $\mathbf F_q$ 上有根。奇特征下，这等价于判别式为平方或零。证明包含 $\infty$，不需要在仿射坐标中另行猜测例外。此固定点解释与 Meagher–Spiga 对 PGL 共轭类型的描述一致，见该论文的 [v2，§3](https://arxiv.org/html/0910.3193v2#S3)。

判别式的具体数值不是射影不变量：$\Delta(\lambda M)=\lambda^2\Delta(M)$。不过其零、非零平方、非平方三种类型是射影不变量。因此可以使用任意可逆矩阵代表计算乘积，但不能要求不同归一化给出相同的判别式数值。

设 $g(D)$ 是实际最短有向圈长度。对任意正整数 $k$，有精确等价

\[
g(D(q,S))>k
\quad\Longleftrightarrow\quad
\Delta(M_{s_\ell}\cdots M_{s_1})\text{ 为非平方元}
\quad\text{对全部 }1\leq\ell\leq k,\ s_i\in S.
\]

标签允许重复，矩阵乘积的右端先作用。若某个正词固定 $x$，依次作用标签就给出从 $x$ 出发的闭有向走；其中含有长度不超过词长的有向圈。反向则沿一条最短有向圈选择各边的标签，立即得到有固定点的正词。这检查的是所有实际短圈，不是预选的某种返回路线。特别地，$k\geq2$ 的条件同时排除了双向边。

在不同像条件下，完整反例的判据就是令

\[
k=\left\lceil\frac{q+1}{r}\right\rceil
\]

并满足全部上述正词非平方条件；等价地，需要 $\tau(D)\leq g(D)-1$。判据本身没有证明这种标签集存在。

## 六顶点手算对照

在 $\mathbf F_5$ 中取

\[
A=\begin{pmatrix}0&3\\1&1\end{pmatrix},\qquad
B=\begin{pmatrix}2&1\\1&4\end{pmatrix}.
\]

两个变换分别是 $A(x)=3/(x+1)$ 与 $B(x)=(2x+1)/(x+4)$。按顶点顺序 $0,1,2,3,4,\infty$，完整邻接数据为：

| 顶点 | $A(x)$ | $B(x)$ | 出邻域 |
| --- | --- | --- | --- |
| $0$ | $3$ | $4$ | $\{3,4\}$ |
| $1$ | $4$ | $\infty$ | $\{4,\infty\}$ |
| $2$ | $1$ | $0$ | $\{1,0\}$ |
| $3$ | $2$ | $1$ | $\{2,1\}$ |
| $4$ | $\infty$ | $3$ | $\{\infty,3\}$ |
| $\infty$ | $0$ | $2$ | $\{0,2\}$ |

每行有两个不同元素，每列也出现两次，表中没有自环或反向成对的边。圈 $0\to4\to\infty\to0$ 表明 $g=3$，所以

\[
n=6,\quad r=2,\quad\tau=3,\quad g=3.
\]

均匀顶点权重 $z_v=1/2$ 和均匀行对偶权重 $1/2$ 各给出值 $3$，覆盖最优性无需数值优化。

此图确实不是顶点传递图：$N^+(2)=\{1,0\}$ 内部没有边，而 $N^+(0)=\{3,4\}$ 内部有边 $4\to3$。任意有向图自同构必须保持“出邻域内部是否有边”这一性质，故不能把 $2$ 映到 $0$。这也排除了把该图视为某个循环 Cayley 图的重标记。

矩阵核验可与邻接表分开进行。直接在模 $5$ 下相乘得到

\[
A^{-1}=\begin{pmatrix}3&1\\2&0\end{pmatrix},\quad
AB=\begin{pmatrix}3&2\\3&0\end{pmatrix},\quad
A^{-1}B=\begin{pmatrix}2&2\\4&2\end{pmatrix},\quad
A^2B=\begin{pmatrix}4&0\\1&2\end{pmatrix}.
\]

对应判别式满足

\[
\Delta(A)=\Delta(B)=\Delta(AB)=3,\qquad
\Delta(A^{-1}B)=2,\qquad
\Delta(A^2B)=4.
\]

非平方元为 $2,3$，而 $4$ 是平方元。两个标签各自都是六循环，故平方也没有固定点；$BA$ 与 $AB$ 共轭，所以全部长度一、二的正词都没有固定点。$A^2B$ 固定 $0$，作用顺序正是 $0\xrightarrow{B}4\xrightarrow{A}\infty\xrightarrow{A}0$。这里列出的 $\Delta(A^{-1}B)=2$ 使用显示的实际逆矩阵；换用其标量倍数只能保证平方类型不变。

本对照说明完整的非顶点传递图可以从这套矩阵条件产生，并达到 $g=\tau$。要形成反例还需将覆盖压到 $g-1$ 或更低；这里差额仍为 $1$。本记录不把这个低阶对照当成高围长性能证据。

## 真子群范围排除

以下结论只用于上面无标签碰撞的规则构造。

**命题。** 假设 $q$ 为奇素幂，$S$ 满足不同像条件，且

\[
k=\left\lceil\frac{q+1}{r}\right\rceil\geq5,\qquad g(D(q,S))>k.
\]

则 $H=\langle S\rangle$ 必须等于 $\operatorname{PSL}_2(q)$ 或 $\operatorname{PGL}_2(q)$。

这里所用的外部前提是 Dickson 子群类型分类，以及真子域群保持相应子直线的事实；可核对 Cameron–Omidi–Tayfeh-Rezaie 的 [2006 年正式论文，Theorem 2、Lemma 12–14](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v13i1r50/pdf/)。Faber 的 [v4，Theorem D，PDF 第 4–5 页](https://arxiv.org/pdf/1112.1999v4) 独立列出全部子群类型，其中 D(9) 明确给出 PSL/PGL 两种子域群在环境 PGL 群中的共轭唯一性。以下是针对本构造的推导，不使用子群数量或完整轨道计数。

先看小参数：若 $r=1$，有限置换在 $q+1$ 个顶点上必有长度至多 $q+1=k$ 的圈，已经矛盾。若 $r\geq2$ 且 $k\geq5$，则 $q+1>4r\geq8$，因而 $q\geq9$；结论不会依赖 $q=3,5,7$ 的特殊同构约定。

另外，每个 $s\in S$ 的阶都大于 $k$，否则正词 $s^{\operatorname{ord}(s)}=1$ 的长度至多 $k$。按子群类型分别处理：

* 固定一点的子群，包括初等阿贝尔型及其相应半直积，不含任何可用的无固定点标签。
* $A_4,S_4,A_5$ 中所有元素的阶至多为 $5$，与标签阶必须大于 $k\geq5$ 矛盾。
* 在二面体群中，循环子群以外的元素都是对合，故标签只能留在其循环子群内；循环型也直接落入同一情形。可用标签必须来自 nonsplit torus，因为 split torus 的元素固定射影点。完整 nonsplit torus 的阶为 $q+1$，在 $X$ 上正则作用；其中任意标签子集给出循环 Cayley 图，故 CH 已成立。所用 Cayley 情形有 [Nathanson 的完整书面证明，v1，Theorem 7](https://arxiv.org/pdf/math/0603469v1)。
* 若 $H$ 是真子域型 $\operatorname{PSL}_2(q_0)$ 或 $\operatorname{PGL}_2(q_0)$，则由 Faber D(9) 可在 $\operatorname{PGL}_2(q)$ 内共轭到标准子域系数模型。因此它保持 $\mathbf F_{q_0}\cup\{\infty\}$，在原标记中即保持一个大小为 $q_0+1$ 的子直线 $Y$。Cameron 等人的 Lemma 14 另给出该轨道的存在性。限制到 $Y$ 后仍然没有自环且每行有 $r$ 个不同像，所以 $r\leq q_0$。由于子域是真子域，有 $q\geq q_0^2$，从而

    \[
    k\geq\left\lceil\frac{q_0^2+1}{q_0}\right\rceil=q_0+1.
    \]

    子直线上的有限无汇点图必有长度至多 $q_0+1\leq k$ 的有向圈，矛盾。这里并没有假定子直线上更强的 CH 结论。

分类中留下的只有全域的 PSL 和 PGL。这一必要条件没有排除全族，也不能据此断言生成全群就能通过短词条件。

## 尚未解决的输入问题

这个来源留下一个精确问题：能否找到奇素幂 $q$ 和标签集 $S$，使不同标签的商均无固定点，全部长度至多 $\lceil(q+1)/|S|\rceil$ 的正词也无固定点？在目标阈值至少为 $5$ 时，候选还必须生成全域 PSL 或 PGL。

这里的难点是同时控制不同类型的乘积：不同标签的商负责消除同一行的碰撞，任意短正词负责消除图中的所有短圈。Meagher–Spiga 研究的 derangement graph 以群元素为顶点；本构造只借用其中的不同像条件，目标图的顶点却是射影点。该文的独立集定理不提供这里需要的短正词性质，其 derangement graph 是 Cayley 图也不使 $D(q,S)$ 自动成为 Cayley 图。

当前没有选定任何较大 $q$ 的计算实验，也没有证明存在高围长竞争实例。后续若继续此来源，实质的新输入应是满足较长正词条件的完整标签集，或针对全群生成情形的有效结构限制。仅换用非交换矩阵、只查单个标签的阶、或只核对成对乘积，都没有闭合这个缺口。

## 来源与复核

* Karen Meagher、Pablo Spiga，*An Erdős–Ko–Rado theorem for the derangement graph of PGL(2,q) acting on the projective line*，采用 [arXiv:0910.3193v2](https://arxiv.org/abs/0910.3193v2)，2010-10-21 版本；读取 §1–3。这里只使用 derangement graph 的定义与固定点/特征值类型，不引用其主定理作为 CH 排除。
* P. J. Cameron、G. R. Omidi、B. Tayfeh-Rezaie，*3-Designs from PGL(2,q)*，*Electronic Journal of Combinatorics* **13** (2006)，R50；采用 [2006-05-19 正式发表 PDF](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v13i1r50/pdf/)，读取 Theorem 2、Lemma 12–14 及子直线证明。只在奇特征范围内使用子群类型与子直线存在性。
* Xander Faber，*Finite p-Irregular Subgroups of PGL(2,k)*，采用 [arXiv:1112.1999v4](https://arxiv.org/abs/1112.1999v4)，2024-10-07 版本；读取 Theorem D，特别是 PDF 第 5 页的 D(9)，用来明确两种子域群在环境 PGL 群中的共轭前提。这里采用的是该 arXiv 版本，不把它与 *La Matematica* **2** (2023), 479–522 的正式发表版混同。
* Melvyn B. Nathanson，*The Caccetta–Haggkvist conjecture and additive number theory*，采用 [arXiv:math/0603469v1](https://arxiv.org/abs/math/0603469v1)，2006-03-20 版本；使用 Theorem 7 的 Cayley 情形，并核对 Theorem 8 的顶点传递前提。该前提不能仅由置换作用形式获得。

来源访问日期为 2026-09-13。上述图定义、覆盖推导、判别式等价、六顶点数据与非顶点传递证明均在本记录中完整给出。独立子智能体 `/root/independent_fresh_input/mobius_obstruction` 在未运行研究代码的情况下复核了完整邻接表、入出度、自环/双向边、三圈、覆盖最优性、所有显示的矩阵积及非顶点传递证据，并对真子群归约进行了单独的原文前提审查。

本记录的证据来源只有书面推导、有限次手算和上述原文核对；没有执行研究代码、导入计算模型、运行求解器或进行参数枚举。
