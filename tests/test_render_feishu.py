from mktagi_notify import Message, Severity
from mktagi_notify.render.feishu_card import card, plain_text


def test_card_shape():
    payload = card(Message(title="Q/USDT 急拉", text="涨跌幅 **+5.39%**"))
    assert payload["schema"] == "2.0"
    assert payload["header"]["title"]["content"] == "Q/USDT 急拉"
    assert payload["header"]["template"] == "grey"
    assert payload["body"]["elements"] == [
        {"tag": "markdown", "text_size": "normal", "content": "涨跌幅 **+5.39%**"}
    ]


def test_severity_template():
    for severity, template in [
        (Severity.INFO, "grey"),
        (Severity.SUCCESS, "green"),
        (Severity.WARNING, "orange"),
        (Severity.DANGER, "red"),
    ]:
        payload = card(Message(title="t", text="x", severity=severity))
        assert payload["header"]["template"] == template


def test_fields_are_two_columns():
    payload = card(Message(title="t", text="x", fields={"时间": "13:37", "金额": "5 USDT"}))
    column_set = payload["body"]["elements"][1]
    assert column_set["tag"] == "column_set"
    left, right = column_set["columns"]
    assert (
        left["elements"][0]["content"]
        == "<font color=grey>时间</font>\n<font color=grey>金额</font>"
    )
    assert right["elements"][0]["content"] == "13:37\n5 USDT"


def test_url_is_bottom_button():
    payload = card(Message(title="t", text="x", fields={"a": "b"}, url="http://h/"))
    button = payload["body"]["elements"][-1]
    assert button["tag"] == "button"
    assert button["behaviors"] == [{"type": "open_url", "default_url": "http://h/"}]


def test_no_extra_elements_without_fields_or_url():
    payload = card(Message(title="t", text="x"))
    assert len(payload["body"]["elements"]) == 1


def test_plain_text_puts_url_last():
    text = plain_text(Message(title="标题", text="备注", fields={"金额": "5"}, url="http://h/"))
    assert text == "标题\n金额：5\n备注\nhttp://h/"


def test_defaults_unchanged_by_optional_args():
    message = Message(title="t", text="x")
    assert card(message, mention_user_ids=(), header_tags=()) == card(message)
    assert set(card(message)["header"]) == {"title", "template"}


def test_mention_goes_first():
    payload = card(Message(title="t", text="x"), mention_user_ids=["u1", "u2"])
    assert payload["body"]["elements"][0]["content"] == "<at id=u1></at> <at id=u2></at>\nx"


def test_header_decorations_and_footer():
    payload = card(
        Message(title="t", text="x"),
        header_icon_img_key="img_1",
        subtitle="知会 · deploy",
        header_tags=[("P0", "red")],
        footer="MKTAGI 通知中心",
    )
    header = payload["header"]
    assert header["icon"] == {"tag": "custom_icon", "img_key": "img_1"}
    assert header["subtitle"]["content"] == "知会 · deploy"
    assert header["text_tag_list"][0]["color"] == "red"
    assert payload["body"]["elements"][-1]["content"] == "<font color=grey>MKTAGI 通知中心</font>"


def test_card_drops_body_equal_to_title():
    payload = card(Message(title="赢了", text="赢了", fields={"a": "b"}))
    assert [e["tag"] for e in payload["body"]["elements"]] == ["column_set"]
    payload = card(Message(title="赢了", text="赢了"), mention_user_ids=["u_1"])
    assert payload["body"]["elements"] == [
        {"tag": "markdown", "text_size": "normal", "content": "<at id=u_1></at>"}
    ]


def test_plain_text_drops_body_equal_to_title():
    assert plain_text(Message(title="赢了", text="赢了")) == "赢了"


def test_compact_card_shape_and_colors():
    from mktagi_notify.render.feishu_card import compact_card

    for severity, color in [
        (Severity.INFO, "grey"),
        (Severity.SUCCESS, "green"),
        (Severity.WARNING, "orange"),
        (Severity.DANGER, "red"),
    ]:
        payload = compact_card(Message(title="赢了", text="赢了", severity=severity))
        assert "header" not in payload
        assert payload["schema"] == "2.0"
        assert payload["body"]["padding"] == "8px 12px 8px 12px"
        assert payload["body"]["elements"] == [
            {
                "tag": "markdown",
                "text_size": "normal",
                "content": f"<font color={color}>**赢了**</font>",
            }
        ]


def test_compact_card_mention_and_url():
    from mktagi_notify.render.feishu_card import compact_card

    msg = Message(title="t", text="t", url="http://h/")
    (line,) = compact_card(msg, mention_user_ids=["u_1"])["body"]["elements"]
    assert line["content"] == "<at id=u_1></at> <font color=grey>**t**</font> [查看](http://h/)"
