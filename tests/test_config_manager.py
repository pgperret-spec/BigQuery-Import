from app.config_manager import ConfigManager


def test_auto_add_default_object(tmp_path):
    c = tmp_path / "config.yaml"
    c.write_text("source:\n  type: network\n  network_path: /tmp\nobjects: []\n")
    mgr = ConfigManager(str(c))
    obj = mgr.add_default_object_config("new_obj", "new_obj*.csv", "p")
    assert obj.object_name == "new_obj"
    assert mgr.find_object_config("new_obj123.csv") is not None
