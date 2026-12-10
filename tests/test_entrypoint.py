"""The entrypoint must hand the body cap to waitress, not only to Flask."""
from __future__ import annotations

import proxyseerr.__main__ as entry


def test_waitress_enforces_body_cap(monkeypatch):
    monkeypatch.setenv("ENGLISH_SONARR_URL", "http://eng:8989")
    monkeypatch.setenv("ENGLISH_SONARR_API_KEY", "ENGKEY")
    monkeypatch.setenv("ANIME_SONARR_URL", "http://ani:8989")
    monkeypatch.setenv("ANIME_SONARR_API_KEY", "ANIKEY")
    monkeypatch.setenv("PROXY_API_KEY", "0123456789abcdef0123")
    monkeypatch.setenv("MAX_BODY_BYTES", "4096")
    for name in ("ENGLISH_RADARR_URL", "ENGLISH_RADARR_API_KEY",
                 "ANIME_RADARR_URL", "ANIME_RADARR_API_KEY"):
        monkeypatch.delenv(name, raising=False)

    calls = []

    class FakeServer:
        def run(self):
            return None

    def fake_create_server(app, **kwargs):
        calls.append(kwargs)
        return FakeServer()

    monkeypatch.setattr(entry, "create_server", fake_create_server)
    monkeypatch.setattr(entry, "probe_instances", lambda settings: None)

    assert entry.main() == 0
    assert calls and all(c["max_request_body_size"] == 4096 for c in calls)
