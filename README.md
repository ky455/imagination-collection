# imagination-collection

一个尽量收录全的公开集合：GitHub 上不只有项目，还有各种生活类型和人类发布的各种东西——工具、免费服务、学生与生活资源、健康、文化、职业、家庭……这里把它们分门别类收录在一起。

## 它怎么运转

```
公开集合仓（本仓，广泛收录）──┐
服务器搜集程序 ───────────────┤→ 处理（去重/核实/打标签/归节点）→ 私人信息库 → imagination.wang 平台
```

本仓是**来源池**，不是最终展示：条目状态为「已收录、待处理」，经处理核实后才进入私人信息库并上平台。人类在这里的发布与投稿，也帮助发现新的信息和资源。

## 分类（共 1486 条）

- [集合的集合（各主题 Awesome 清单，含生活/健康/文化/职业等）](categories/collections.md)（677 条）
- [自托管工具](categories/selfhosted-tools.md)（188 条）
- [免费 API](categories/free-apis.md)（108 条）
- [免费服务与额度](categories/free-services.md)（113 条）
- [学生福利与资源](categories/student.md)（180 条）
- [健康与心理健康](categories/health.md)（97 条）
- [生活（育儿/理财/饮食等）](categories/life.md)（123 条）

## 数据

- `data/entries.json`：结构化条目（名称/链接/来源/上游分类/状态）
- `data/processing-queue.json`：待处理队列（尚未进入私人信息库的候选）
- `sources/registry.json`：上游来源登记（含许可证）
- `scripts/absorb_upstream.py`：吸收上游清单的脚本（只取链接事实，不复制上游简介）

## 投稿

欢迎投稿任何对人有用的东西，不限于代码项目：生活资源、免费服务、学生福利、健康与文化资源都可以。规则见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可

本仓的汇编与自写内容以 CC0 发布。收录条目只含名称与链接，权利归原作者，来源见 `sources/registry.json`。
