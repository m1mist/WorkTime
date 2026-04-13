# 个人工作时间记录工具（Worktime）

一个基于 `Python + PyQt6 + SQLite` 的本地桌面工具，用于个人工作时间记录、区间汇总和考勤回溯。

当前版本重点：

- 实时计时（开始/停止）
- 主界面内联添加记录（不弹窗）
- 编辑记录（弹窗）
- 午休自动扣除
- 区间总览（按天）
- 区间工作天数与平均时长
- 区间选择记忆（重启后恢复）

---

## 1. 目录结构

```text
time/
├── main.py
├── requirements.txt
├── README.md
├── docs/
│   └── 2026-04-13-worktime-tracker-design.md
└── app/
    ├── __init__.py
    ├── config.py
    ├── database.py
    ├── timer.py
    ├── calculator.py
    └── ui/
        ├── __init__.py
        ├── main_window.py
        ├── timer_widget.py
        ├── record_table.py
        ├── record_dialog.py
        ├── summary_widget.py
        └── settings_dialog.py
```

---

## 2. 启动方式

```bash
cd /mnt/SSD980/time
pip install -r requirements.txt
python3 main.py
```

---

## 3. 本地数据与配置

程序运行时会在用户目录下创建 `~/.worktime/`：

- `data.db`：SQLite 数据库
- `config.json`：配置文件（午休、区间记忆）
- `.timer_state`：计时异常恢复临时文件

### 3.1 `config.json` 示例

```json
{
  "lunch_break": {
    "start": "12:00",
    "end": "13:00"
  },
  "last_range": {
    "start": "2026-03-25",
    "end": "2026-04-07"
  }
}
```

### 3.2 数据表 `time_records`

字段：

- `id`：主键
- `start_time` / `end_time`：开始结束时间
- `duration_minutes`：原始时长（分钟，内部存储单位）
- `note`：备注
- `created_at`：创建时间
- `source`：`timer` / `manual`

> 界面按小时展示，但底层仍按分钟存储，便于兼容和计算稳定性。

---

## 4. 主要功能说明

## 4.1 实时计时

- 点击“开始”启动计时
- 点击“停止”写入一条 `timer` 记录
- 异常关闭后，重启会提示恢复未结束计时

入口代码：

- `app/timer.py`
- `app/ui/main_window.py`（`start_timer` / `stop_timer` / `_handle_recovery_if_needed`）

## 4.2 添加记录（无弹窗）

主界面直接录入：

- 日期（选择器）
- 开始时间（`HH:MM`）
- 结束时间（`HH:MM`）
- 备注

点击“添加记录”直接保存，带格式与时序校验。

入口代码：

- `app/ui/timer_widget.py`（内联输入）
- `app/ui/main_window.py`（`add_manual_record`）

## 4.3 编辑 / 删除记录

- 编辑：选中记录后弹窗修改
- 删除：选中记录后确认删除

入口代码：

- `app/ui/main_window.py`（`edit_selected_record` / `delete_selected_record`）
- `app/ui/record_dialog.py`（编辑弹窗）

## 4.4 汇总与区间总览

展示内容：

- 今日工作时长（小时）
- 本周工作时长（小时）
- 区间工作时长（小时）
- 区间工作天数（剔除 0 工时天）
- 平均时长（小时/天）
- 区间日期总览（按天：日期、上班、下班、有效工时）

入口代码：

- `app/ui/summary_widget.py`
- `app/ui/main_window.py`（`query_range_summary`）

---

## 5. 关键计算规则

## 5.1 午休扣除

对每条记录按“与午休时段重叠分钟数”进行扣减，得到有效工时。

实现：

- `app/calculator.py`
  - `calculate_lunch_overlap_minutes`
  - `calculate_effective_minutes`
  - `total_effective_minutes_for_records`

## 5.2 区间工作天数

仅统计 `有效工时 > 0` 的日期。

因此：

- 没有记录或有效工时为 0 的日期不计入“区间工作天数”
- 平均时长按“区间总时长 / 区间工作天数”计算

---

## 6. 后续常见修改指南

## 6.1 修改“添加记录”交互

看这两个文件：

- `app/ui/timer_widget.py`：输入控件
- `app/ui/main_window.py`：保存逻辑

## 6.2 修改汇总口径

看：

- `app/calculator.py`
- `app/ui/main_window.py`（区间循环汇总）

## 6.3 修改展示单位（小时/分钟）

看：

- `app/ui/record_table.py`
- `app/ui/summary_widget.py`

## 6.4 修改午休默认值或配置结构

看：

- `app/config.py`
- `app/ui/settings_dialog.py`

## 6.5 增加导入/导出

建议新增：

- `app/importer.py`（CSV/文本导入）
- `app/exporter.py`（CSV 导出）

并在 `main_window` 增加按钮入口。

---

## 7. 已知限制（当前版本）

- 跨天记录未做专门交互优化（逻辑可处理，但输入仍按单日）
- 暂无一键导入 UI（目前可脚本导入）
- 暂无可执行文件打包脚本

---

## 8. 变更记录维护

项目根目录有 `CHANGELOG.md`，每次功能改动后请同步更新：

1. 新变更先写入 `[Unreleased]` 区块
2. 按 `Added` / `Changed` / `Fixed` 分类描述
3. 正式发布时将 `[Unreleased]` 内容归入新版本号并标注日期

---

## 9. 建议下一步

- 增加“批量导入（CSV/剪贴板）”
- 增加“导出区间总览为 CSV”
- 将“编辑记录”也改为无弹窗内联模式
- 增加简单自动化测试（计算规则 + 数据层）
