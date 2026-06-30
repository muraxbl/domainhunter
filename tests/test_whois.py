from unittest.mock import patch

from domainhunter.whois import WhoisClient


def test_query():

    client = WhoisClient()

    with patch.object(client, "query", return_value="hello"):

        assert client.query("google.com") == "hello"
