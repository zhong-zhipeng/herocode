
import pytest


@pytest.fixture(autouse=True)
def isolate_herocode_home(tmp_path, monkeypatch):
    """把 HEROCODE_HOME 重定向到测试临时目录，避免污染项目或用户主目录。"""
    home = tmp_path / "herocode-home"
    home.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("HEROCODE_HOME", str(home))
    yield
