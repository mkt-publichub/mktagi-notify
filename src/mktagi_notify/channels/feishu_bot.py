"""飞书应用机器人：用官方 ``lark-oapi`` 调 ``im/v1/messages``。

需要企业自建应用，应用要有「以应用身份发消息」的权限，并把机器人拉进目标群。
官方 SDK 是同步的，这里丢到线程里跑。
"""

from __future__ import annotations

import asyncio
import json
import time
from collections.abc import Sequence
from typing import Any, cast

try:
    import lark_oapi as lark
    from lark_oapi.api.im.v1 import CreateMessageRequest, CreateMessageRequestBody
except ImportError as exc:  # pragma: no cover - 只有没装 extra 时才会走到
    raise ImportError(
        "飞书应用机器人需要官方 SDK：pip install 'mktagi-notify[feishu-bot]'"
    ) from exc

from mktagi_notify.errors import NotifyError
from mktagi_notify.message import Message
from mktagi_notify.render.feishu_card import card, compact_card, plain_text
from mktagi_notify.result import DeliveryResult, elapsed_ms

_RECEIVE_ID_TYPES = ("chat_id", "user_id", "open_id")
_CARD_STYLES = ("card", "compact")
_MSG_TYPES = ("interactive", "text")


class FeishuBot:
    """应用机器人。``receive_id`` 是接收方：默认是群的 ``chat_id``。

    ``receive_id_type`` 改成 ``user_id`` 或 ``open_id`` 就是私聊。
    ``mention_user_ids`` 在卡片正文最前面 @这些人（飞书 user_id）。
    ``card_options`` 原样传给 ``render.feishu_card.card``（头像、副标题、标签、页脚）。
    ``card_style`` 选卡片：``"card"``（默认，完整卡片）或 ``"compact"``（单行小卡片，
    不用 ``card_options``）。
    ``msg_type`` 是飞书消息类型：``"interactive"``（默认，卡片）或 ``"text"``（普通文本，
    此时 ``card_style``、``card_options`` 不起作用）。
    """

    name = "feishu-bot"

    def __init__(
        self,
        app_id: str,
        app_secret: str,
        chat_id: str,
        *,
        receive_id_type: str = "chat_id",
        mention_user_ids: Sequence[str] = (),
        card_options: dict[str, Any] | None = None,
        card_style: str = "card",
        msg_type: str = "interactive",
        client: lark.Client | None = None,
    ) -> None:
        if receive_id_type not in _RECEIVE_ID_TYPES:
            raise ValueError(f"receive_id_type 只能是 {'、'.join(_RECEIVE_ID_TYPES)}")
        if card_style not in _CARD_STYLES:
            raise ValueError(f"card_style 只能是 {'、'.join(_CARD_STYLES)}")
        if msg_type not in _MSG_TYPES:
            raise ValueError(f"msg_type 只能是 {'、'.join(_MSG_TYPES)}")
        self._card_style = card_style
        self._msg_type = msg_type
        self._chat_id = chat_id
        self._receive_id_type = receive_id_type
        self._mention_user_ids = tuple(mention_user_ids)
        self._card_options = card_options or {}
        self._client = client or (
            lark.Client.builder().app_id(app_id).app_secret(app_secret).build()
        )

    def _content(self, message: Message) -> str:
        if self._msg_type == "text":
            text = plain_text(message)
            if self._mention_user_ids:
                at = "".join(f'<at user_id="{uid}"></at>' for uid in self._mention_user_ids)
                text = f"{at} {text}"
            return json.dumps({"text": text}, ensure_ascii=False)
        if self._card_style == "compact":
            body = compact_card(message, mention_user_ids=self._mention_user_ids)
        else:
            body = card(message, mention_user_ids=self._mention_user_ids, **self._card_options)
        return json.dumps(body, ensure_ascii=False)

    async def send(self, message: Message) -> DeliveryResult:
        request = (
            CreateMessageRequest.builder()
            .receive_id_type(self._receive_id_type)
            .request_body(
                CreateMessageRequestBody.builder()
                .receive_id(self._chat_id)
                .msg_type(self._msg_type)
                .content(self._content(message))
                .build()
            )
            .build()
        )

        started = time.perf_counter()
        # lark-oapi 的资源树是动态挂上去的，类型标注成 Optional，这里按运行期实际形状取
        resource = cast(Any, self._client).im.v1.message
        response = await asyncio.to_thread(resource.create, request)
        if not response.success():
            raise NotifyError(f"飞书拒绝了消息：code={response.code} msg={response.msg}")

        message_id = getattr(response.data, "message_id", None)
        return DeliveryResult(
            channel=self.name,
            ok=True,
            message_id=str(message_id) if message_id else None,
            latency_ms=elapsed_ms(started),
        )
