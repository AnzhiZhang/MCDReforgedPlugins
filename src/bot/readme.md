# Bot

[简体中文](readme_cn.md)

> The best carpet bot manager!

## Dependencies

- [MinecraftDataAPI](https://github.com/MCDReforged/MinecraftDataAPI)
- [MoreCommandNodes](../more_command_nodes)

## Usage

`!!bot` View help

`!!bot list [--index <index>] [filters]` Show bot list

`!!bot spawn <name>` Spawn bot

`!!bot kill <name>` Kill bot

`!!bot action <name> [index|action]` Execute bot action(s)

`!!bot tags` View available tags

`!!bot tags <tag> spawn/kill` Spawn/kill bot(s) with tag

`!!bot info <name>` View bot info

`!!bot save <name> [position] [facing] [dimension]` Save bot

`!!bot del <name>` Delete saved bot

`!!bot config <name> <option> <value>` Config bot

### Workflow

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

**--index \<index\>**: Page number, e.g. `--index 1`, default is 0

**--online**: Show online bots

**--saved**: Show saved bots

**--tag \<tag\>**: Filter by tag

### spawn

Spawn bot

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

Kill bot

### action

Execute bot action(s)

`!!bot action <name>` Execute all stored actions

`!!bot action <name> <index>` Execute the stored action at the index, starting from 0

`!!bot action <name> <action>` Execute an action directly without storing it, equivalent to `/player <name> <action>`

Examples:

- `!!bot action Bot use once`
- `!!bot action Bot attack interval 12`

If the argument is an integer, it is treated as `index`

### tags

View available tags and spawn/kill bot(s) with tag

`!!bot tags` View available tags

`!!bot tags <tag> spawn` Spawn bot(s) with tag

`!!bot tags <tag> kill` Kill bot(s) with tag

### info

View bot info

### save

Save bot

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

Delete saved bot

After deletion, the bot will be backed up to the `botBin.json` file in the data directory. If you delete it by mistake, you can use it for manual recovery.

### config

Config bot

### Full Command Tree

```mermaid
flowchart LR
    start(!!bot)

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

## Script

Scripts run a sequence of actions automatically when a bot spawns or before it is killed. They are text files edited by server admins directly, there is no command to edit them.

Each bot has its own directory in the data directory of the plugin:

```text
config/bot/scripts/
└── bot_foo/
    ├── spawn.txt
    └── before_kill.txt
```

The directory name is the full name of the bot, including the prefix and suffix, in lowercase, e.g. `bot_foo`. Create the directories and files yourself, and use UTF-8 encoding. If a bot is renamed, rename its directory as well.

Scripts are read again on every trigger, so changes take effect without reloading the plugin. Missing files are skipped.

### Triggers

| File | When |
| - | - |
| `spawn.txt` | After the bot is online, and `post_join_delay`, game mode and `autoRunActions` are processed |
| `before_kill.txt` | When the bot is being killed by the plugin, before updating its location (`autoUpdate`) and going offline |

The bot is killed only after `before_kill.txt` finishes, including all waits and loops. Further kill requests are ignored in the meantime. It does not run if the bot leaves in other ways, such as death, `/player <name> kill` or server stop.

A script stops if the bot goes offline. A running `spawn.txt` is not stopped by `before_kill.txt`, they run at the same time until the bot is killed.

### Syntax

One statement per line:

| Statement | Description |
| - | - |
| `<action>` | Execute an action, equivalent to `/player <name> <action>` |
| `wait <seconds>` | Wait for some seconds, integer or decimal, cannot be negative |
| `for <count>` ... `end` | Repeat the lines in between, `count` must be a positive integer, can be nested |
| `# <comment>` | Comment, must be on its own line |

Blank lines and leading spaces are ignored. Keywords are in lowercase.

Example:

```text
# Use the item 3 times, then jump twice, and repeat all of them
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

The whole script is checked before running. If it is invalid or cannot be read, a warning is logged and the entire script is skipped, the bot will still be killed as usual for `before_kill.txt`.

`wait` and `for` are only available in scripts, not in stored actions or `!!bot action`.

## Config

### gamemode

Default: `survival`

Game mode of bot

### force_gamemode

Default: `false`

Forcing all bots to use the game mode configured by `gamemode`, if `false`, only saved bots will use the game mode configured by `gamemode`.

### name_prefix

Default: `bot_`

Prefix of bot name

### name_suffix

Default: None

Suffix of bot name

### post_join_delay

Default: `0`

Delay time (seconds) for processing after bot joined. If you are using a non-vanilla server, you may need to adjust this value.

### permissions

Minimum permission to use corresponding command

`spawn` and `kill` are the base permissions of the corresponding commands, and are sufficient for saved bots. For unsaved bots, the following extra permissions can be configured:

- `spawn_unsaved`: Spawn an unsaved bot, including spawning by tag
- `kill_unsaved`: Kill an unsaved bot, including killing by tag

## FastAPI MCDR

The plugin supports the [FastAPI MCDR](../fastapi_mcdr) plugin (>=2.0.0). After installing the FastAPI MCDR plugin, the plugin will automatically register endpoints. You can view the API definition through FastAPI.

Python packages required:

```text
pydantic>=2.0
```

You can use this feature to implement external control, such as a web page for managing bots:

![webpage to manage bots](https://github.com/user-attachments/assets/508689c3-a7d0-4280-ac3d-e9812d32c289)
