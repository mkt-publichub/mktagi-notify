# 变更记录

格式沿用 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，
版本号是 `X.Y.Z` 语义化版本：不兼容的改动升 X，新能力升 Y，修 bug 升 Z。

## [0.1.0] - 2026-12-12

### 新增

- `feishu_card.compact_card()`：不带标题栏的单行小卡片，标题按 `severity` 上色，只有一行：@、彩色粗体标题、有 `url` 时末尾接「查看」链接。
- `FeishuBot` 加 `card_style`（`card` 默认，或 `compact`）和 `msg_type`（`interactive` 默认，或 `text` 发普通文本消息，有 @ 时最前面加 `<at user_id="…"></at>`）。不传时行为与 0.0.3 相同。

### 变更

- `card()` 与 `plain_text()` 在正文与标题相同（没给正文）时不再重复标题：卡片有 @ 时正文区只放 @，没有 @ 就不出现正文元素。

## [0.0.3] - 2026-12-12

### 新增

- `FeishuBot` 加 `receive_id_type`（`chat_id`、`user_id`、`open_id`，后两者用于私聊）、`mention_user_ids`（卡片正文最前面 @人）、`card_options`（传给 `card()`）。
- `feishu_card.card()` 加可选参数 `mention_user_ids`、`header_icon_img_key`、`subtitle`、`header_tags`、`footer`；不传时卡片与 0.0.2 相同。

## [0.0.2] - 2026-11-24

### 变更

- 飞书卡片外观：标题栏按 `severity` 上色（`INFO` 由蓝改灰），字段改两列（灰色字段名 + 值），`url` 改为底部「查看详情」跳转按钮。
- `FeishuWebhook` 卡片发不出去（请求失败或回执 `code` 非 0）时回退发纯文本，链接写在句末；纯文本也失败才抛错。
- 仓库迁到 `mkt-publichub/mktagi-notify`，项目链接同步。

### 新增

- `mktagi_notify.render.feishu_card.plain_text`。

## [0.0.1] - 2026-10-18

### 新增

- `Message`、`Severity`、`DeliveryResult` 三个类型，`Channel` 协议，`fanout` 并发分发。
- 五个通道：`FeishuWebhook`（自定义机器人，自算签名）、`FeishuBot`（应用机器人，官方 `lark-oapi`）、`Telegram`（`python-telegram-bot`）、`Slack`（官方 `slack-sdk`）、`Discord`（`discord.py`）。
- `from_env()` 按环境变量装配通道，凭据不全的通道自动跳过。
- 四个纯函数渲染器：飞书卡片 2.0、Telegram HTML、Discord embed、Slack Block Kit。
