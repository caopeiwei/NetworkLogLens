# NetworkLogLens

Python 3.10+ · UTF-8 · MIT · No external dependencies / 无第三方依赖

Reconstruct observed link outages from exported interface events. Review repeated down messages, missing recoveries and unmatched up events without connecting to a live device.

离线分析已导出的链路状态日志。按设备和接口配对中断与恢复，识别重复告警、无起点的恢复消息和未观察到恢复的接口。

## Run the example / 快速开始

```sh
python networkloglens.py examples/events.txt
python networkloglens.py examples/events.txt --json --strict
```

The sample has five synthetic events. Edge-a is down for 42 seconds. Edge-b has no observed recovery on Gi0/1. A repeated down does not restart the timer. Use --strict to return 1 when any nonblank line is skipped or no events are recognized. Input errors return 2.

示例包含五条模拟日志。edge-a 中断 42 秒，edge-b 的 Gi0/1 没有恢复记录。重复中断不会重置计时。加 --strict 后，遇到无法解析的非空行或没有有效事件时返回 1。读取错误返回 2。

## Input contract / 输入格式

```text
2026-08-01T07:00:00Z edge-a %LINK-3-UPDOWN: Interface Gi0/1, changed state to down
2026-08-01T15:00:42+08:00 edge-a Interface Gi0/1 is up
```

Use a timezone-aware ISO 8601 timestamp, a host name and one of the two message forms shown. Both forms accept up or down. Device and port labels are case-sensitive. Events are sorted by UTC time with input order breaking ties. JSON uses null for unknown end times and durations. A missing recovery may indicate a truncated log. Check skipped line numbers before drawing conclusions. This initial parser expects normalized exports and stores events in memory.

时间戳需含时区，设备名和接口名区分大小写。按 UTC 排序，同一时刻保留输入顺序。未知结束时间和时长在 JSON 中以 null 表示。日志截断也会导致缺失恢复事件，不能据此断定接口仍然中断。只支持上述规范化格式，全部事件会读入内存。

## Roadmap / 后续计划

Add configurable import formats and per-port summaries. 计划增加可配置的导入格式和按端口汇总的统计报告。

## Development / 参与开发

Run from the project directory with Python 3.10 or newer. On Windows, use py -3 if python is unavailable. Run the tests with:

```sh
python -m unittest -v
```

Please include a minimal synthetic example and expected output with bug reports. Never post real credentials or private device configurations.

在项目目录里运行以上命令。反馈问题请提供最小模拟样例及预期输出，避免上传真实凭据、内部配置或生产日志。
