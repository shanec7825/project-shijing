# Project Shijing · 诗境

**Building a Poetry Transformer by Hand**

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/shanec7825/project-shijing/blob/main/Shijing.ipynb) [![MIT](https://img.shields.io/badge/license-MIT-276749)](LICENSE) [研究报告](reports/研究报告.md) · [盲评原文](reports/盲评.md) · [English](#english)

如果每一个权重都可以追溯到手写规则或者一项语料统计，一个小型 Transformer 能写出怎样的五言绝句？

输入「寒灯读信」，种子设为 71，两个模型写出了这样的诗。

| A · 纯手工权重 | B6 · 非梯度统计 |
|:---|:---|
| 竹影摇波面，寒灯映古墙。<br>无眠开故纸，只剩磬声长。 | 烛影明深院，寒风拂早梅。<br>灯前开短札，坐久步声来。 |

两套模型都在本地运行。仓库包含已冻结的权重、词表、构造程序和实验结果。推理无需原诗库、网络服务、API 密钥或 GPU。

## 运行

直接打开 [Colab 笔记本](https://colab.research.google.com/github/shanec7825/project-shijing/blob/main/Shijing.ipynb)，依次执行三个单元。最后一个单元可以改题目与种子。无需挂载 Google Drive。

本地需要 Python 3.11+、NumPy 和 PyTorch。在独立虚拟环境里运行以下命令。

```bash
git clone https://github.com/shanec7825/project-shijing.git
cd project-shijing
python -m pip install -r requirements.txt
python shijing.py 寒灯读信 -m both -s 71
python shijing.py 秋浦送客 -m B -s 71 -n 3
python shijing.py 山寺晚钟 -m A --trace
```

Windows 也可以在装好依赖后双击 `启动作诗.cmd`。连续回车切换种子，输入 `q` 退出。支持项目内的 `.venv`。批量生成可加 `--device cuda`。

```python
from B.model import Model

poet = Model("cpu")
for result in poet.generate(["秋浦送客", "寒灯读信"], [71, 71]):
    print(result["title"], result["poem"])
```

## 一首诗的十二步

第一版只写**仄起首句不入韵**的五绝。模型先后选择 12 个单字或双字词元。前三句按 2、1、2 字组织，末句按 2、2、1 字组织。末句先决定韵脚，再补主语，输出时恢复正常语序。

- **[A · Strict Handcrafted Transformer](A/)** 的语义、配价、音韵和投影均由手工定义。A 在语料计数前冻结。
- **[B6 · Heuristic Learning Transformer](B/)** 继承手工基线，独立扩展词表、场景与转折机制。利用 52,062 篇唐诗计算相邻字、隔字、位置和篇章共现证据，做特征分解，再量化统计投影。
- 两个模型均有一层因果自注意力、七个注意力头及 ReLU 前馈层。词元位置和重字由显式约束控制。两组都没有使用反向传播、梯度下降或预训练权重。

可以亲自检验第二句如何影响末句。在相同题目、相同种子下关闭取韵头，或只关闭 B 的统计通道。

```bash
python shijing.py 寒灯读信 -m B -s 71 --off rhyme
python shijing.py 寒灯读信 -m B -s 71 --off stats
```

## 结果与边界

冻结后用 24 题、每题 16 个种子分别生成 384 首。以下数字可在[完整指标](reports/metrics.json)、[对照实验](reports/interventions.json)和[存储账本](reports/storage.json)中核对。

| 指标 | A | B6 |
|---|---:|---:|
| 带槽位词项 | 482 | 776 |
| 非零权重数值位 | 13,457 | 324,810 |
| 压缩权重文件 | 25,064 B | 313,542 B |
| 二、四句通过韵表检查 | 384 / 384 | 384 / 384 |
| 关闭取韵头后合韵 | 25 / 384 | 19 / 384 |
| 不同诗句 | 1,136 / 1,536 | 1,050 / 1,536 |
| 在参考库中命中连续五字 | 4 / 1,536 | 9 / 1,536 |

在所检查的语料中，两组都未发现连续两句或整首重合。查重不能排除其他版本、间接化用或库外重合。音韵检查接受可能读音，未逐一消解多音字。

单名独立 AI 评阅者对 12 对匿名样本给出 B 胜 7、A 胜 3、平 2。样本小，未证明文学优势。题目中的具体人物、事件与时空关系容易丢失。例如《海棠初谢》两组都没有写到海棠。[查看失败样本与逐题评语](reports/盲评.md)。

## 复现

```bash
# 仅依赖推理包，核验冻结摘要、因果注意力和隔离推理
python lab/verify.py

# 重建会下载约 96 MB 的固定版本语料和一页韵表
python -m pip install -r requirements-build.txt
python lab/replay.py
```

重建在仓库内的 `work/rebuild/` 中进行。再次运行会核对已完成阶段的文件摘要并续跑。想测试中断恢复，可先执行 `python lab/replay.py --new --pause-after DATA`，再执行 `python lab/replay.py`。

在工作副本内运行 `python lab/data.py` 准备共享缓存后，可用 `python experiments.py width.json` 批量比较候选宽度，或用 `python lab/evaluate.py` 重算查重与吞吐。实验命令会更新研究记录，建议使用独立分支。公开测试题用于回归，后续选型应另取新题。

| 内容 | 文件 |
|---|---|
| 手工构造与统计投影 | [A/build.py](A/build.py) · [B/statistics_b.py](B/statistics_b.py) · [B/build.py](B/build.py) |
| 评测协议、样本和历史 | [协议](lab/protocol.json) · [A 输出](runs/A/held.json) · [B 输出](runs/B/held.json) · [六轮实验](runs/) |
| 研究过程 | [研究报告](reports/研究报告.md) · [技术审计](reports/审计.md) · [资料与设计](reports/资料与设计.md) |
| 数据与许可 | [数据清单](reports/DATA_MANIFEST.json) · [上游 MIT 声明](licenses/chinese-poetry.txt) |

### English

Project Shijing is a small, offline Transformer for classical Chinese five-character quatrains. Model A uses hand-designed weights. Model B6 adds non-gradient statistics and an eigendecomposition of character co-occurrences from Tang poetry. Both models use constrained decoding and a single causal attention block. There is no gradient training, pretrained checkpoint, external model call or verse retrieval during inference.

Run the [self-contained notebook](Shijing.ipynb) or install the dependencies and run `python shijing.py 寒灯读信 -m both -s 71`. Use `python lab/verify.py` for an offline smoke test. The first release covers one metrical form. Its small AI-only blind evaluation does not establish a literary winner.

## License

项目原创代码与权重采用 [MIT License](LICENSE)。上游 [chinese-poetry/chinese-poetry](https://github.com/chinese-poetry/chinese-poetry/tree/b8594f81a89752241442f2ce267d6f66f96704ee) 保留原有许可。仓库不分发原始诗歌数据库或外部辞书。

思路来自 [Jiayi Weng · Beating Neural Nets with Code](https://trinkle23897.github.io/beating-neural-nets/) 与 [Vals AI · A Language Model Built by Hand](https://www.vals.ai/research/hand-built-language-model)。
