# AstrBot Plugin: Time Reporting (整点报时)

一个简单的 AstrBot 整点报时插件，支持自定义报时图片和报时频率。

## 功能特性

-   ⏰ **整点报时**：每小时（或自定义频率）自动发送报时消息。
-   🖼️ **自定义图片**：根据当前小时发送对应的图片（支持 `.gif`）。
-   ⚙️ **灵活配置**：支持开启/关闭特定群组的报时，支持设置报时频率。
-   💾 **持久化配置**：配置自动保存，重启不丢失。

## 安装

1.  将本插件目录 `astrbot_plugin_time_reporting` 放置在 AstrBot 的 `data/plugins/` 目录下。
2.  确保 `pic` 目录下包含 `1.gif` 到 `12.gif` 的图片文件。
3.  重启 AstrBot。

## 指令使用

| 指令 | 描述 | 示例 |
| :--- | :--- | :--- |
| `/tr on` | 开启当前群组的整点报时 | `/tr on` |
| `/tr off` | 关闭当前群组的整点报时 | `/tr off` |
| `/tr interval [num]` | 设置报时频率（小时） | `/tr interval 1` (每小时)<br>`/tr interval 3` (每3小时) |
| `/tr test [hour]` | 测试报时（发送指定小时的报时消息） | `/tr test` (当前时间)<br>`/tr test 10` (10点) |

## 配置说明

插件配置文件位于 `data/config/astrbot_plugin_time_reporting_config.json` (自动生成)。

```json
{
    "target_groups": ["group_id_1", "group_id_2"],
    "interval": 3
}
```

## 贡献

欢迎提交 Issue 和 Pull Request！
