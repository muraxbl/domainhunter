from domainhunter.esnic import parse_availability
from domainhunter.models import Status


def test_parse_esnic_registered_domain():
    html = """
    <table>
      <tr>
        <th><a>example.es</a></th>
        <td><img alt="no" title="No disponible"></td>
        <td>Registrado.</td>
      </tr>
      <tr>
        <th>example.com.es</th>
        <td><img alt="yes" title="Disponible"></td>
      </tr>
    </table>
    """

    assert parse_availability(html, "example.es") is Status.TAKEN


def test_parse_esnic_available_domain():
    html = """
    <table>
      <tr>
        <th>domainhunter-noexiste.es</th>
        <td><img alt="yes" title="Disponible"></td>
      </tr>
    </table>
    """

    assert parse_availability(html, "domainhunter-noexiste.es") is Status.FREE


def test_parse_esnic_unknown_response():
    assert parse_availability("<html>Error temporal</html>", "example.es") is Status.UNKNOWN
