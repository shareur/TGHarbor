import pytest

from tgharbor.telegram.links import MessageReference, MessageReferenceError, parse_message_link


@pytest.mark.parametrize(
    ("link", "expected"),
    [
        ("https://t.me/example_channel/123", MessageReference("example_channel", 123)),
        ("https://telegram.me/example_channel/123/", MessageReference("example_channel", 123)),
        ("https://t.me/c/123456789/42", MessageReference("-100123456789", 42)),
        ("https://t.me/vcx5j0wa1e35b/281?single", MessageReference("vcx5j0wa1e35b", 281)),
        (
            "https://t.me/example_channel/123?single",
            MessageReference("example_channel", 123),
        ),
        (
            "https://www.t.me/example_channel/123/?single",
            MessageReference("example_channel", 123),
        ),
        (
            "https://telegram.me/example_channel/123?single",
            MessageReference("example_channel", 123),
        ),
        (
            "https://t.me/c/123456789/42?single",
            MessageReference("-100123456789", 42),
        ),
        (
            "https://t.me/c/123456789/42/?single",
            MessageReference("-100123456789", 42),
        ),
    ],
)
def test_parse_single_message_link(link: str, expected: MessageReference) -> None:
    assert parse_message_link(link) == expected


@pytest.mark.parametrize(
    ("query_free", "single"),
    [
        ("https://t.me/vcx5j0wa1e35b/281", "https://t.me/vcx5j0wa1e35b/281?single"),
        (
            "https://www.t.me/example_channel/123/",
            "https://www.t.me/example_channel/123/?single",
        ),
        (
            "https://telegram.me/example_channel/123",
            "https://telegram.me/example_channel/123?single",
        ),
        ("https://t.me/c/123456789/42", "https://t.me/c/123456789/42?single"),
        ("https://t.me/c/123456789/42/", "https://t.me/c/123456789/42/?single"),
    ],
)
def test_single_flag_normalizes_to_query_free_reference(query_free: str, single: str) -> None:
    assert parse_message_link(single) == parse_message_link(query_free)


@pytest.mark.parametrize(
    ("link", "expected"),
    [
        ("  https://t.me/vcx5j0wa1e35b/281?single  ", MessageReference("vcx5j0wa1e35b", 281)),
        ("\n\thttps://t.me/c/123456789/42?single\n", MessageReference("-100123456789", 42)),
    ],
)
def test_single_link_trims_surrounding_whitespace(link: str, expected: MessageReference) -> None:
    assert parse_message_link(link) == expected


def test_parsed_reference_contains_no_query_or_suffix() -> None:
    reference = parse_message_link("https://t.me/vcx5j0wa1e35b/281?single")

    assert reference == MessageReference("vcx5j0wa1e35b", 281)
    assert reference == parse_message_link("https://t.me/vcx5j0wa1e35b/281")
    assert reference.chat == "vcx5j0wa1e35b"
    assert reference.message_id == 281
    assert "?" not in reference.chat
    assert "single" not in repr(reference)


@pytest.mark.parametrize(
    "link",
    [
        "http://t.me/example_channel/1",
        "https://evil.example/example_channel/1",
        "https://t.me/example_channel",
        "https://t.me/example_channel/1?single=true",
        "https://t.me/example_channel/1 https://t.me/example_channel/2",
        "https://t.me/c/123/1/2",
        "https://t.me/s/example_channel/1",
        "https://t.me:invalid/example_channel/1",
    ],
)
def test_reject_unsupported_or_multiple_links(link: str) -> None:
    with pytest.raises(MessageReferenceError):
        parse_message_link(link)


@pytest.mark.parametrize(
    "link",
    [
        "http://t.me/vcx5j0wa1e35b/281?single",
        "https://evil.example/vcx5j0wa1e35b/281?single",
        "https://t.me./vcx5j0wa1e35b/281?single",
        "https://t.me/s/vcx5j0wa1e35b/281?single",
        "https://t.me/vcx5j0wa1e35b/281/extra?single",
        "https://t.me/c/123456789/42/extra?single",
        "https://user@t.me/vcx5j0wa1e35b/281?single",
        "https://user:pass@t.me/vcx5j0wa1e35b/281?single",
        "https://t.me:443/vcx5j0wa1e35b/281?single",
        "https://t.me:8443/vcx5j0wa1e35b/281?single",
    ],
)
def test_reject_single_flag_with_unsafe_url_components(link: str) -> None:
    with pytest.raises(MessageReferenceError):
        parse_message_link(link)


@pytest.mark.parametrize(
    "link",
    [
        "https://@t.me/channel/281",
        "https://@t.me/channel/281?single",
        "https://:@t.me/channel/281",
        "https://:@t.me/channel/281?single",
        "https://:pass@t.me/channel/281",
        "https://:pass@t.me/channel/281?single",
        "https://user:@t.me/channel/281",
        "https://user:@t.me/channel/281?single",
        "https://t.me:0/channel/281",
        "https://t.me:0/channel/281?single",
        "https://t.me:00/channel/281",
        "https://t.me:00/channel/281?single",
        "https://t.me:/channel/281",
        "https://t.me:/channel/281?single",
        "https://@t.me/c/123456789/42",
        "https://@t.me/c/123456789/42?single",
        "https://t.me:0/c/123456789/42",
        "https://t.me:0/c/123456789/42?single",
    ],
)
def test_reject_explicit_empty_userinfo_and_ports(link: str) -> None:
    with pytest.raises(MessageReferenceError):
        parse_message_link(link)


@pytest.mark.parametrize(
    "link",
    [
        "https://t.me/vcx5j0wa1e35b/281?single=1",
        "https://t.me/vcx5j0wa1e35b/281?single=",
        "https://t.me/vcx5j0wa1e35b/281?single&",
        "https://t.me/vcx5j0wa1e35b/281?single&single",
        "https://t.me/vcx5j0wa1e35b/281?single&foo=bar",
        "https://t.me/vcx5j0wa1e35b/281?foo=single",
        "https://t.me/vcx5j0wa1e35b/281?other",
        "https://t.me/vcx5j0wa1e35b/281?Single",
        "https://t.me/vcx5j0wa1e35b/281?SINGLE",
        "https://t.me/vcx5j0wa1e35b/281?%73ingle",
        "https://t.me/vcx5j0wa1e35b/281?sing%6ce",
        "https://t.me/vcx5j0wa1e35b/281?",
        "https://t.me/vcx5j0wa1e35b/281??single",
        "https://t.me/vcx5j0wa1e35b/281?single?",
        "https://t.me/vcx5j0wa1e35b/281?single/",
        "https://t.me/vcx5j0wa1e35b/281#",
        "https://t.me/vcx5j0wa1e35b/281#fragment",
        "https://t.me/vcx5j0wa1e35b/281?single#",
        "https://t.me/vcx5j0wa1e35b/281?single#fragment",
    ],
)
def test_reject_malformed_or_unsupported_query_variants(link: str) -> None:
    with pytest.raises(MessageReferenceError):
        parse_message_link(link)


@pytest.mark.parametrize(
    "link",
    [
        "https://t.me/vcx5j0wa1e35b/281%3Fsingle",
        "https://t.me/vcx5j0wa1e35b/281%23single",
        "https://t.me/vcx5j0wa1e35b/281%2F?single",
        "https://t.me/c/123456789%2F42?single",
        "https://t.me/vcx5j0wa1e35b/0?single",
        "https://t.me/vcx5j0wa1e35b/01?single",
        "https://t.me/vcx5j0wa1e35b/-1?single",
        "https://t.me/vcx5j0wa1e35b/abc?single",
        "https://t.me/c/0/42?single",
        "https://t.me/c/123456789/0?single",
        "https://t.me/c/123456789/01?single",
        "https://t.me/abcd/281?single",
        "https://t.me/" + "a" * 33 + "/281?single",
        "https://t.me/bad-name/281?single",
        "https://t.me/vcx5j0wa1e35b/ 281?single",
        "https://t.me/vcx5j0wa1e35b/281 ?single",
        "https://t.me/vcx5j0wa1e35b/281\u00a0?single",
        "\x00https://t.me/vcx5j0wa1e35b/281?single",
        "https://t.me/vcx5j0wa1e35b/281?single\x00",
        "\x7fhttps://t.me/vcx5j0wa1e35b/281?single",
        "https://t.me/vcx5j0wa1e35b/281?single https://t.me/vcx5j0wa1e35b/282",
        "https://t.me/vcx5j0wa1e35b/281?single\nhttps://t.me/vcx5j0wa1e35b/282",
    ],
)
def test_reject_encoded_separators_malformed_ids_and_whitespace(link: str) -> None:
    with pytest.raises(MessageReferenceError):
        parse_message_link(link)
