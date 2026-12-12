"""飞书消息卡片 2.0。自定义机器人和应用机器人共用这一份对象。

外观约定见 wiki ``ai-env/notify.md``：标题栏按消息种类上色，正文两列字段，
底部一个跳转按钮指向主链接。
"""

from __future__ import annotations

from collections.abc import Sequence

from mktagi_notify.message import Message, Severity

_TEMPLATES = {
    Severity.INFO: "grey",
    Severity.SUCCESS: "green",
    Severity.WARNING: "orange",
    Severity.DANGER: "red",
}


def _fields(fields: dict[str, str]) -> dict:
    """两列字段：左列灰色字段名，右列字段值，逐行对应。"""
    names = "\n".join(f"<font color=grey>{key}</font>" for key in fields)
    values = "\n".join(fields.values())
    return {
        "tag": "column_set",
        "flex_mode": "bisect",
        "columns": [
            {
                "tag": "column",
                "width": "weighted",
                "weight": 1,
                "elements": [{"tag": "markdown", "text_size": "normal", "content": names}],
            },
            {
                "tag": "column",
                "width": "weighted",
                "weight": 1,
                "elements": [{"tag": "markdown", "text_size": "normal", "content": values}],
            },
        ],
    }


def _mentions(user_ids: Sequence[str]) -> str:
    return " ".join(f"<at id={uid}></at>" for uid in user_ids)


_FONT_COLORS = {
    Severity.INFO: "grey",
    Severity.SUCCESS: "green",
    Severity.WARNING: "orange",
    Severity.DANGER: "red",
}


def compact_card(message: Message, *, mention_user_ids: Sequence[str] = ()) -> dict:
    """单行小卡片，不带标题栏：``[@人] 粗体彩色标题 [查看](url)``，只有这一行。

    适合一句话的通知；颜色按 ``severity`` 上在标题字上。
    """
    mentions = _mentions(mention_user_ids)
    line = f"<font color={_FONT_COLORS[message.severity]}>**{message.title}**</font>"
    if mentions:
        line = f"{mentions} {line}"
    if message.url:
        line += f" [查看]({message.url})"
    return {
        "schema": "2.0",
        "config": {"update_multi": True},
        "body": {
            "direction": "vertical",
            "padding": "8px 12px 8px 12px",
            "elements": [{"tag": "markdown", "text_size": "normal", "content": line}],
        },
    }


def card(
    message: Message,
    *,
    mention_user_ids: Sequence[str] = (),
    header_icon_img_key: str | None = None,
    subtitle: str | None = None,
    header_tags: Sequence[tuple[str, str]] = (),
    footer: str | None = None,
) -> dict:
    """渲染成卡片对象。

    自定义机器人发的是 ``{"msg_type": "interactive", "card": <本对象>}``；
    应用机器人把本对象序列化成 ``content``。

    可选参数默认不改变卡片外观：``mention_user_ids`` 在正文最前面 @人（飞书 user_id）；
    ``header_icon_img_key`` 是标题栏左侧图标的 image_key；``subtitle`` 是副标题；
    ``header_tags`` 是标题右侧的标签，每项 ``(文字, 颜色)``，颜色取飞书的 ``red``、``orange``、
    ``blue`` 等；``footer`` 是底部一行灰色小字。
    """
    mentions = _mentions(mention_user_ids)
    # 正文与标题相同（发送方没给正文）时不重复：只留 @，没有 @ 就不放正文元素
    body = "" if message.text == message.title else message.text
    text = f"{mentions}\n{body}" if mentions and body else mentions or body
    elements: list[dict] = (
        [{"tag": "markdown", "text_size": "normal", "content": text}] if text else []
    )
    if message.fields:
        elements.append(_fields(message.fields))
    if message.url:
        elements.append(
            {
                "tag": "button",
                "type": "default",
                "size": "medium",
                "text": {"tag": "plain_text", "content": "查看详情"},
                "behaviors": [{"type": "open_url", "default_url": message.url}],
            }
        )

    if footer:
        elements.append(
            {
                "tag": "markdown",
                "text_size": "notation",
                "content": f"<font color=grey>{footer}</font>",
            }
        )

    header: dict = {
        "title": {"tag": "plain_text", "content": message.title},
        "template": _TEMPLATES[message.severity],
    }
    if subtitle:
        header["subtitle"] = {"tag": "plain_text", "content": subtitle}
    if header_icon_img_key:
        header["icon"] = {"tag": "custom_icon", "img_key": header_icon_img_key}
    if header_tags:
        header["text_tag_list"] = [
            {"tag": "text_tag", "text": {"tag": "plain_text", "content": text}, "color": color}
            for text, color in header_tags
        ]

    return {
        "schema": "2.0",
        "config": {"update_multi": True},
        "header": header,
        "body": {
            "direction": "vertical",
            "padding": "12px 12px 12px 12px",
            "elements": elements,
        },
    }


def plain_text(message: Message) -> str:
    """卡片发不出去时的纯文本：标题、字段、正文，链接写在句末。"""
    lines = [message.title]
    lines.extend(f"{key}：{value}" for key, value in message.fields.items())
    if message.text != message.title:
        lines.append(message.text)
    if message.url:
        lines.append(message.url)
    return "\n".join(lines)
