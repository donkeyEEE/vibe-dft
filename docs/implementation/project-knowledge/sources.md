# 来源基线与分发依赖

## 本仓库

起点 HEAD 为 `8c2982c6584951df0834e689484064e675ca9758`，实际文件摘要及权限见 paths.tsv。
迁移以原文件及章节为来源，保留文件内部的原始引文和适用许可。遇到同主题副本须先对正文及引文，再确定整合；仅同名不足以判断重复。

## AICC

本地参考仓库：`reference/AI-Computational-Chemist/`。
2026-10-26 核验 HEAD：`e27b555ecfee3a7b66472c19c93b01ad0a1ccae1`。
该克隆只用于开发时阅读，初始化资料及测试包不得依赖它。

本地 LICENSE 声明：Creative Commons Attribution-NonCommercial 4.0 International，
Copyright (c) 2026 The AICC authors (JCLiu Group, Nankai University)。
适配纳入时保留作者署名、来源、[许可链接](https://creativecommons.org/licenses/by-nc/4.0/)、修改说明及非商业限制。
不要把接纳后的材料统一标成本仓库许可。此处是本地许可证核验记录，未声称已完成资料接纳。

候选为 knowledge/ 内的科学知识及各工具实践资料；具体条目须经内容审阅并加入 content-map 后才纳入初始库。
同主题整合以现有知识及各自证据为基础，不将 AICC 当作覆盖已有项目认识的权威。

## 其他第三方资产

ppt-master 的 LICENSE、scripts/pptx_shapes/data 下 NOTICE 和许可证，paper2ppt 的 LICENSE 和 licenses/，以及各文件内来源说明须随实际分发依赖保留。
Cangjie 的 legacy 来源保持原样，不参与资料提取。
初始库不能整目录复制自带工具或模板库；逐项区分工具依赖与项目可适配资产，保留依赖闭包及运行格式。

选定接纳范围：aicc-plan.tsv 的 18 份科学主题及 12 份 VASP 操作参考（以实际清单计数为准）。来源仓库为 https://github.com/JCLiuGroup/AI-Computational-Chemist ，适配时将未复制的工具/编排路径改为该版本的原始来源链接，不将 AICC 的运行协议移植为本插件协议。
