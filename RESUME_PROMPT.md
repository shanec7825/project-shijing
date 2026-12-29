# 复现实验与后续研究

从 README.md 运行离线检验。用 python lab/replay.py 重建，断点按签名续跑。语料仅存放于工作目录 work/。研究日志在 RESEARCH_LOG.md，版本和摘要在 BEST_MODEL.json。实验队列见 EXPERIMENT_QUEUE.json。

A 保持纯手工，不能用 B 的语料统计回写。禁止梯度训练、预训练权重和检索原诗生成。已公开的测试集只用于回归，新的研究需另设保留集。
