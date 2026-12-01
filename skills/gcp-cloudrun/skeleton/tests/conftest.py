"""Shared pytest fixtures. Move to: skills/gcp-cloudrun/tests/conftest.py. You write every line.

TODO:
- a fixture that loads fixtures/flags.json and fixtures/users.json (path relative to this file, not the cwd)
- a `client` fixture: create_app(InMemoryRepo()) -> app.test_client()
- register/skip logic for the `emulator` marker if you don't do it in pytest.ini
"""
