from click.testing import CliRunner
from unittest.mock import patch, MagicMock
import cli


@patch('cli.requests.get')
def test_list_command(mock_get):
    mock_get.return_value.status_code = 200
    mock_get.return_value.json.return_value = [{"id": 1, "name": "A"}]
    runner = CliRunner()
    result = runner.invoke(cli.cli, ['list'])
    assert result.exit_code == 0
    assert '"name": "A"' in result.output


@patch('cli.requests.post')
def test_add_command(mock_post):
    mock_post.return_value.status_code = 201
    mock_post.return_value.json.return_value = {"id": 1, "name": "New"}
    runner = CliRunner()
    result = runner.invoke(cli.cli, ['add', '--name', 'New', '--price', '2.5', '--stock', '3'])
    assert result.exit_code == 0
    assert '"name": "New"' in result.output


@patch('cli.requests.get')
def test_get_command_not_found(mock_get):
    mock_get.return_value.status_code = 404
    runner = CliRunner()
    result = runner.invoke(cli.cli, ['get', '999'])
    assert result.exit_code == 0
    assert 'Not found' in result.output


@patch('cli.requests.patch')
def test_update_command(mock_patch):
    mock_patch.return_value.status_code = 200
    mock_patch.return_value.json.return_value = {"id": 1, "price": 5.0}
    runner = CliRunner()
    result = runner.invoke(cli.cli, ['update', '1', '--price', '5.0'])
    assert result.exit_code == 0
    assert '"price": 5.0' in result.output


@patch('cli.requests.delete')
def test_delete_command(mock_delete):
    mock_delete.return_value.status_code = 200
    mock_delete.return_value.json.return_value = {"deleted": 1}
    runner = CliRunner()
    result = runner.invoke(cli.cli, ['delete', '1'])
    assert result.exit_code == 0
    assert '"deleted": 1' in result.output
