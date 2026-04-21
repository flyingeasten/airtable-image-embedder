# PLAN — Technical Implementation Plan

**项目：airtable-image-embedder**

------

## 1. 架构设计

采用分层架构：

```
Core（核心逻辑）
   ↑
CLI（Agent）
UI（人工）
```

------

## 2. 项目结构

```
airtable-image-embedder/
│
├─ app/
│  ├─ core/
│  │  ├─ csv_reader.py
│  │  ├─ image_parser.py
│  │  ├─ image_fetcher.py
│  │  ├─ excel_writer.py
│  │  ├─ pipeline.py
│  │  └─ models.py
│  │
│  ├─ cli/
│  │  └─ main.py
│  │
│  ├─ ui/
│  │  └─ main.py
│  │
│  └─ utils/
│
├─ requirements.txt
└─ README.md
```

------

## 3. 核心模块设计

------

### 3.1 csv_reader

职责：

- 读取 CSV
- 返回 DataFrame

------

### 3.2 image_parser

职责：

- 从字符串提取 URL

方法：

```
def extract_url(cell_value: str) -> Optional[str]
```

------

### 3.3 image_fetcher

职责：

- 下载图片
- 返回本地路径

功能：

- URL 去重缓存
- 超时控制
- 错误处理

------

### 3.4 excel_writer

职责：

- 写 Excel
- 插入图片

技术：

- openpyxl

------

### 3.5 pipeline（核心入口）

```
def run_embed_pipeline(
    input_csv: str,
    image_column: str,
    output_xlsx: str,
    image_height: int = 100
) -> dict:
```

------

## 4. 数据流

```
CSV → 解析 → URL → 下载 → Excel → 插图 → 输出
```

------

## 5. 关键技术点

------

### 5.1 图片缩放

- 保持比例
- 限制高度

------

### 5.2 Excel 插图

- anchor 到单元格
- 调整 row height

------

### 5.3 URL 解析

- 正则匹配括号内容

------

## 6. CLI 设计

推荐使用：

- `typer`

结构：

```
@app.command()
def embed(...):
    run_embed_pipeline(...)
```

------

## 7. UI 技术方案

推荐：

- Tkinter（第一版）

功能：

- 文件选择
- 参数输入
- 调用 pipeline
- 展示日志

------

## 8. 日志设计

输出：

```
[OK] CSV loaded
[OK] Images embedded: 120
[WARN] Failed: 5
```

------

## 9. 错误处理

| 场景     | 处理 |
| -------- | ---- |
| 列不存在 | 报错 |
| URL 失效 | 跳过 |
| 下载失败 | 记录 |
| 空值     | 忽略 |

------

## 10. 开发阶段计划

### Phase 1（核心）

- CSV 读取
- URL 解析
- 下载
- Excel 输出

------

### Phase 2（CLI）

- 参数解析
- 命令封装

------

### Phase 3（UI）

- 简单界面
- 调用 pipeline

------

### Phase 4（优化）

- 日志
- 错误提示
- 参数增强

------

## 11. 未来扩展

- 支持多图片
- 支持 JSON 附件
- 支持 Airtable API
- 支持批量处理
- 支持图片本地归档
- 支持 Agent 自动流程

------

# ✅ 总结

你现在已经有了一套非常标准、可扩展的设计：

- ✔ 明确场景（Airtable CSV → 带图 Excel）
- ✔ 分层架构（Core / CLI / UI）
- ✔ Agent 友好（CLI）
- ✔ 可成长为 skills

------

## 👉 下一步我建议

直接进入：

👉 **代码初始化（Core + CLI skeleton）**

我可以帮你一版做到：

- 能跑
- 能生成 Excel
- CLI 可用

然后你再慢慢加 UI。

你只要说一句：

👉 “开始写代码”