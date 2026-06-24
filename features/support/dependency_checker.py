import importlib


def try_import_package(package_name: str) -> bool:
    """
    Attempts to import the specified package by name.
    Returns True if successful, False otherwise.
    """
    try:
        importlib.import_module(package_name)
        return True
    except ImportError:
        return False
