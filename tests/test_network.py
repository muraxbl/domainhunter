from unittest.mock import patch

from domainhunter.network import USER_AGENT, tls_context, urlopen


def setup_function():
    tls_context.cache_clear()


def test_tls_context_combines_system_and_certifi_roots():
    with (
        patch("domainhunter.network.ssl.create_default_context") as create_context,
        patch("domainhunter.network.certifi.where", return_value="/ca/certifi.pem"),
    ):
        context = tls_context()

    assert context is create_context.return_value
    context.load_verify_locations.assert_called_once_with(cafile="/ca/certifi.pem")


def test_tls_context_is_cached():
    with patch("domainhunter.network.ssl.create_default_context") as create_context:
        assert tls_context() is tls_context()

    create_context.assert_called_once_with()


def test_urlopen_uses_verified_context():
    context = object()

    with (
        patch("domainhunter.network.tls_context", return_value=context),
        patch("domainhunter.network.urllib.request.urlopen") as opener,
    ):
        urlopen("https://example.test", timeout=20)

    request = opener.call_args.args[0]
    assert request.full_url == "https://example.test"
    assert dict((key.casefold(), value) for key, value in request.header_items())[
        "user-agent"
    ] == USER_AGENT
    assert opener.call_args.kwargs == {"timeout": 20, "context": context}


def test_urlopen_preserves_an_explicit_user_agent():
    import urllib.request

    request = urllib.request.Request(
        "https://example.test", headers={"User-Agent": "Custom/1"}
    )

    with patch("domainhunter.network.urllib.request.urlopen") as opener:
        urlopen(request, timeout=20)

    sent = opener.call_args.args[0]
    headers = dict((key.casefold(), value) for key, value in sent.header_items())
    assert headers["user-agent"] == "Custom/1"
