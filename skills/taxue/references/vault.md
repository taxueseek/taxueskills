# 个人数据入口（vault 接入规范）

> 所有 `taxue-*` 引用个人素材库/工作站/记忆库时走本规范，正文不写死个人路径。

## 五级发现链（命中即停）

1. 本次对话用户指定路径
2. 环境变量 `TAXUE_VAULT`
3. 配置文件 `~/.taxue/config.json` 的 `entries.{入口名}`（本机专用，永不入公开仓）
4. 常见位置探测：`~/素材库`、`~/知识库`、`./素材库`
5. 均无 → 三态问询：**接入已有库**（写入配置） / **从零新建** / **无库轻用**（跳过落盘，方法论照常）

## 命名与配置约定

入口名统一 `{skill短名}_{用途}`（如 `learn_inbox`、`learn_atoms`、`content_workstation`、`industry_memory`、`state_archive_visual`），配置存完整 `~` 路径。各 skill 仅声明所需入口名、语义与无库降级行为。

*vault 规范 v1.1*
