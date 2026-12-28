# Bot

[English](README.md)

> 最好用的地毯模组假人管理器！

## 依赖

- [MinecraftDataAPI](https://github.com/MCDReforged/MinecraftDataAPI)
- [MoreCommandNodes](../more_command_nodes)

## 使用方法

`!!bot` 等同于 `!!bot list`

`!!bot help` 查看帮助

`!!bot list [--index <index>] [filters]` 显示假人列表

`!!bot spawn <name>` 上线假人

`!!bot kill <name>` 下线假人

`!!bot action <name> [index|action]` 执行假人动作

`!!bot script <name> <script>` 对假人执行自定义脚本

`!!bot tags` 查看可用标签

`!!bot tags <tag> spawn/kill` 上线/下线带有标签的假人

`!!bot info <name>` 查看假人信息

`!!bot save <name> [position] [facing] [dimension]` 保存假人

`!!bot del <name>` 删除保存的假人

`!!bot config <name> <option> <value>` 配置假人

### 工作流

```mermaid
sequenceDiagram
    participant Player/Console
    participant Online Bots
    participant Saved Bots

    Player/Console-->>Online Bots: !!bot spawn (player)
    Saved Bots-->>Online Bots: !!bot spawn
    Online Bots-->>Online Bots: !!bot kill
    Online Bots-->>Saved Bots: !!bot save
    Player/Console-->>Saved Bots: !!bot save [location]
    Saved Bots-->>Saved Bots: !!bot del
```

### list

**--index \<index\>**：页码，例如 `--index 1`，默认为 0

**--online**：显示在线假人

**--saved**：显示保存的假人

**--tag \<tag\>**：按标签过滤

### spawn

上线假人

```mermaid
flowchart TD
    start([spawn])
    is_saved{Saved?}
    is_player{Running by Player?}

    start --> is_saved
    is_saved -->|Yes| spawn1(Spawn at Saved Location)
    is_saved -->|No| is_player
    is_player -->|Yes| spawn2(Spawn at player's Location)
    is_player -->|No| error1([Not Saved Error])
```

### kill

下线假人

### action

执行假人动作

`!!bot action <name>` 执行保存的全部动作

`!!bot action <name> <index>` 执行指定索引的已保存动作，索引从 0 开始

`!!bot action <name> <action>` 直接执行动作，无需事先保存，等同于执行 `/player <name> <action>`

例如：

- `!!bot action foo use once`
- `!!bot action foo attack interval 12`

如果参数是整数，会被视为 `index`

### script

对在线的假人执行[自定义脚本](#自定义脚本)，例如 `!!bot script foo farm`

### tags

查看可用标签和上线/下线带有标签的假人

`!!bot tags` 查看可用标签

`!!bot tags <tag> spawn` 上线带有标签的假人

`!!bot tags <tag> kill` 下线带有标签的假人

### info

查看假人信息

### save

保存假人

```mermaid
flowchart TD
    start([save])
    with_location{Has Location?}
    online{Online or Saved?}
    is_player{Running by Player?}

    start --> with_location
    with_location -->|Yes| save3(Save at Input Location)
    with_location -->|No| online

    online -->|Yes| save1(Save at Bot's Location)
    online -->|No| is_player
    is_player -->|Yes| save2(Save at player's location)
    is_player -->|No| error1([Bot Not Exists])
```

### del

删除保存的假人

删除后会备份假人到数据目录中的 `botBin.json` 文件。如果发生误删，可以用于手动恢复。

### config

配置假人

### 完整指令树

```mermaid
flowchart LR
    start(!!bot)

    start --> help(help)

    start --> list(list)
    list --> list_index["--index &lt;index&gt;"]
    list --> list_online[--online]
    list --> list_saved[--saved]
    list --> list_tag["--tag &lt;tag&gt;"]

    start --> spawn(spawn)
    spawn --> spawn_name("&lt;name&gt;")

    start --> kill(kill)
    kill --> kill_name("&lt;name&gt;")

    start --> action(action)
    action --> action_name("&lt;name&gt;")
    action_name --> action_name_index["&lt;index&gt;"]
    action_name --> action_name_action["&lt;action&gt;"]

    start --> script(script)
    script --> script_name("&lt;name&gt;")
    script_name --> script_name_script["&lt;script&gt;"]

    start --> tags(tags)
    tags --> tags_tag["&lt;tag&gt;"]
    tags_tag --> tags_tag_spawn(spawn)
    tags_tag --> tags_tag_kill(kill)

    start --> info(info)
    info --> info_name("&lt;name&gt;")

    start --> save(save)
    save --> save_name("&lt;name&gt;")
    save_name --> save_name_position["&lt;position&gt;"]
    save_name_position --> save_name_position_facing["&lt;facing&gt;"]
    save_name_position_facing --> save_name_position_facing_dimension["&lt;dimension&gt;"]

    start --> del(del)
    del --> del_name("&lt;name&gt;")

    start --> config(config)
    config --> config_name("&lt;name&gt;")
    config_name --> config_name_name("name &lt;newName&gt;")
    config_name --> config_name_position("position &lt;position&gt;")
    config_name --> config_name_facing("facing &lt;facing&gt;")
    config_name --> config_name_dimension("dimension &lt;dimension&gt;")
    config_name --> config_name_comment("comment &lt;comment&gt;")
    config_name --> config_name_actions(actions)
    config_name --> config_name_tags(tags)
    config_name --> config_name_autoLogin("autoLogin &lt;autoLogin&gt;")
    config_name --> config_name_autoRunActions("autoRunActions &lt;autoRunActions&gt;")
    config_name --> config_name_autoUpdate("autoUpdate &lt;autoUpdate&gt;")

    config_name_actions --> config_name_actions_append("append &lt;action&gt;")
    config_name_actions --> config_name_actions_insert("insert &lt;index&gt; &lt;action&gt;")
    config_name_actions --> config_name_actions_delete("delete &lt;index&gt")
    config_name_actions --> config_name_actions_edit("edit &lt;index&gt; &lt;action&gt;")
    config_name_actions --> config_name_actions_clear(clear)

    config_name_tags --> config_name_tags_append["append &lt;tag&gt;"]
    config_name_tags --> config_name_tags_insert["insert &lt;index&gt; &lt;tag&gt;"]
    config_name_tags --> config_name_tags_delete["delete &lt;index&gt"]
    config_name_tags --> config_name_tags_edit["edit &lt;index&gt; &lt;tag&gt;"]
    config_name_tags --> config_name_tags_clear[clear]
```

## 脚本

脚本为文本文件，由服务器管理员直接编辑，放在 `config/bot/scripts/` 下。每次执行时重新读取，修改后无需重载插件。

### 自定义脚本

所有假人共用，路径为 `config/bot/scripts/<脚本名>.txt`，使用 `!!bot script <name> <script>` 执行，无需填写 `.txt` 后缀，脚本名不能包含空格。

例如，`!!bot script foo farm` 会执行 `config/bot/scripts/farm.txt`。脚本执行完毕后会回复结果，如果假人中途下线，脚本会停止。

### 触发脚本

为单个假人自动执行，放在 `config/bot/scripts/<假人名>/` 下，目录名为假人的完整名称，例如 `bot_foo`。

| 文件 | 触发时机 |
| - | - |
| `spawn.txt` | 假人上线后 |
| `before_kill.txt` | 假人下线前 |

### 语法

每行一条语句：

| 语句 | 说明 |
| - | - |
| `<action>` | 执行动作，等同于 `/player <name> <action>` |
| `wait <seconds>` | 等待若干秒，支持小数 |
| `for <count>` ... `end` | 重复执行，`count` 为正整数，可嵌套 |
| `# ...` | 注释 |

空行和行首空格会被忽略，关键字均为小写。例如：

```text
# 使用物品 3 次，然后跳跃 2 次，并将以上全部重复一遍
for 2
    for 3
        use once
        wait 0.5
    end
    jump once
    wait 1
    jump once
end
```

执行前会检查整个脚本，如果脚本有误或无法读取，会跳过整个脚本。触发脚本会在日志中输出警告，自定义脚本会回复错误信息。对于 `before_kill.txt`，假人仍会正常下线。

`wait` 和 `for` 仅支持脚本，不能用于动作列表或 `!!bot action`。

## 配置

### gamemode

默认值: `survival`

生成假人的游戏模式

### force_gamemode

默认值: `false`

是否强制所有假人使用 `gamemode` 配置的游戏模式，如果为 `false`，只有已保存的假人会使用 `gamemode` 配置的游戏模式。

### name_prefix

默认值: `bot_`

假人名称前缀

### name_suffix

默认值: 无

假人名称后缀

### post_join_delay

默认值: `0`

假人上线后延迟处理的时间（秒），如果您使用非原版服务端，可能需要调整该值。

### permissions

使用对应指令的最低权限

`spawn` 和 `kill` 为对应指令的基础权限，对于已保存的假人仅需该权限。对于未保存的假人，可以设置以下额外权限：

- `spawn_unsaved`：上线未保存的假人（包括通过标签上线）
- `kill_unsaved`：下线未保存的假人（包括通过标签下线）

## FastAPI MCDR

该插件支持 [FastAPI MCDR](../fastapi_mcdr) 插件（>=2.0.0），当安装 FastAPI MCDR 插件后，该插件会自动注册端点，您可以通过 FastAPI 查看接口定义。

Python 包要求：

```text
pydantic>=2.0
```

您可以利用该功能实现外部控制，例如一个管理假人的网页：

![管理假人的网页](https://github.com/user-attachments/assets/508689c3-a7d0-4280-ac3d-e9812d32c289)
