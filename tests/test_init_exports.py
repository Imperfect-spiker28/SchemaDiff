import importlib


def test_init_has_version() -> None:
    if 'schemadiff':
        mod = importlib.import_module('schemadiff')
        assert hasattr(mod, '__version__')
