# 笔记归档（个人数据源配置）

目标路径读 `~/.taxue/config.json` `entries`（详 `../taxue/references/vault.md`），关键词表维护在 `scripts/categories.py`。
- **数据源**：`~/Library/Application Support/pcsuite/database/NoteSync.db`（vivo PC 套件 `NoteCache` 表）
- **视觉归档**（`state_archive_visual`）：01_水墨国画/02_剪纸皮影/03_刺绣织锦/04_纸雕灯彩/05_雕塑摆件/06_摄影人像/07_海报平面/08_城市建筑/09_动漫插画/10_产品静物/11_纹样图腾/12_氛围场景/13_英文结构化/14_多格序列/15_其他视觉
- **其他归档**（`state_archive_misc`）：01_写作创作/02_投资理财/03_思维框架/04_职场求职/05_工具技巧/06_生活随记

```bash
python3 ~/.agents/skills/taxue-state/scripts/archive_notes.py              # 全量跳过已归档 guid
python3 ~/.agents/skills/taxue-state/scripts/archive_notes.py --since 2    # 近 2 天
python3 ~/.agents/skills/taxue-state/scripts/archive_notes.py --dry-run    # 预览不写盘
python3 ~/.agents/skills/taxue-state/scripts/archive_notes.py --db /path/to/NoteSync.db
```

流程：手机同步 `NoteCache` → `--dry-run` 后归档 → 查 `15_其他视觉` 补词改 `categories.py` → 精品对照 `taxue-creative-style`（F1-F9）提炼。
