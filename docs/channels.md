# 通道配置与边界

## 飞书自定义机器人 `FeishuWebhook`

- 凭据：群设置 → 机器人 → 添加自定义机器人，拿到的 webhook 地址。开了「签名校验」再加 secret。
- 用的是消息卡片 2.0（`interactive`），`severity` 映射到标题栏颜色：info 灰、success 绿、warning 橙、danger 红；字段排成两列（灰色字段名 + 值），`url` 是底部「查看详情」按钮。
- 卡片发不出去（请求失败或回执 code 非 0）时，再发一条纯文本（标题、字段、正文，链接写在句末）；纯文本也失败才抛错。
- 官方没有 SDK，签名按[官方文档](https://open.feishu.cn/document/client-docs/bot-v3/add-custom-bot)自己实现：`HMAC-SHA256("{timestamp}\n{secret}", 空数据)` 再 Base64，随 `timestamp`、`sign` 字段发送。时间戳偏离当前时间超过 1 小时会被拒（code 19021）。
- 没有 message_id 回执，`DeliveryResult.message_id` 恒为 `None`。

## 飞书应用机器人 `FeishuBot`

- 凭据：企业自建应用的 app_id / app_secret，以及目标群的 chat_id。
- 需要应用开通「以应用身份发消息」权限，并把机器人拉进目标群；否则返回 230002 之类的错误码。
- 用官方 SDK `lark-oapi`，卡片对象与自定义机器人是同一份（`mktagi_notify.render.feishu_card.card`）。
- `receive_id_type` 默认 `chat_id`；改成 `user_id` 或 `open_id`，第三个参数就是人的 ID，等于私聊。
- `mention_user_ids` 在卡片正文最前面 @人，写法是卡片 markdown 的 `<at id=飞书user_id></at>`。
- `card_style` 选卡片：`card`（默认，完整卡片）或 `compact`（`compact_card()`，单行小卡片，不带标题栏，只有一行，不用 `card_options`）。
- `msg_type="text"` 发普通文本消息（内容是 `plain_text()`），有 `mention_user_ids` 时最前面加 `<at user_id="…"></at>`；此时 `card_style`、`card_options` 不起作用。
- 正文与标题相同（没给正文）时，卡片不重复标题：有 @ 只放 @，没有 @ 不放正文元素；纯文本同理。
- `card_options` 传给 `card()`：标题栏图标（`header_icon_img_key`，要先在飞书上传图片拿 image_key）、副标题、标题右侧标签、页脚。

## Telegram `Telegram`

- 凭据：@BotFather 拿的 token，以及 chat_id（群是负数，频道 `@name` 也行）。话题再给 `thread_id`。
- 用 `python-telegram-bot` 的 `Bot`，只发出站消息，不启动轮询。
- HTML 解析模式，`**粗体**` 转 `<b>`，正文里的 `<`、`>`、`&` 会转义。超过 4096 字符截断。
- 代理走环境变量（`HTTP_PROXY`/`HTTPS_PROXY`），包内不提供代理参数。

## Slack `Slack`

- 凭据：Slack App 的 Incoming Webhook 地址。
- 用官方 `slack-sdk` 的 `WebhookClient`，同时发 `text`（通知栏用）和 `blocks`（Block Kit）。
- webhook 只能发到它绑定的那个频道。要发多个频道或改消息，需要 bot token，暂不支持。

## Discord `Discord`

- 凭据：频道设置 → 整合 → Webhook 的地址。
- 用 `discord.py` 的 `SyncWebhook`（同步，内部 requests），省掉 aiohttp 会话管理。
- 发的是 embed：标题 256、描述 4096、字段值 1024、字段最多 25 个，超了截断。

## 共同的失败语义

- 平台拒绝（返回码非成功）：抛 `NotifyError`，消息里带平台给的 code / status，不带凭据。
- 网络错误、返回体不是 JSON：抛 `NotifyError`。
- `fanout` 把上述异常转成 `DeliveryResult(ok=False, error=...)`，不向上抛。

## 一个通道要多装什么

| 通道 | 需要装的 extra | 主依赖之外的库 |
| --- | --- | --- |
| 飞书自定义机器人 | 无 | 只需要 `httpx` |
| 飞书应用机器人 | `feishu-bot` | `lark-oapi` |
| Telegram | `telegram` | `python-telegram-bot`（LGPL-3.0） |
| Slack | `slack` | `slack-sdk` |
| Discord | `discord` | `discord.py` |

没装对应 extra 时，`from mktagi_notify.channels import Telegram` 会抛带安装提示的 `ImportError`，不影响其他通道。
