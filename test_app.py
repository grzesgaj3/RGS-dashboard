import json
import urllib.error
from unittest.mock import patch

import app as dashboard


class FakeResponse:
    status = 200

    def __init__(self, body=b'{"ok": true}'):
        self._body = body

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def test_proxy_forwards_path_query_and_post_body():
    seen = {}

    def fake_urlopen(req, timeout):
        seen['url'] = req.full_url
        seen['data'] = req.data
        seen['method'] = req.get_method()
        return FakeResponse()

    with patch.object(dashboard, 'urlopen', fake_urlopen), dashboard.app.test_client() as client:
        response = client.post('/api/device/chart?view=day', json={'a': 1})

    assert response.status_code == 200
    assert seen['url'] == 'http://localhost:8080/api/device/chart?view=day'
    assert seen['method'] == 'POST'
    assert json.loads(seen['data']) == {'a': 1}
    assert response.json == {'ok': True}


def test_proxy_preserves_api_error_status():
    error = urllib.error.HTTPError('url', 409, 'conflict', {}, None)
    error.read = lambda: b'{"message": "already pending"}'

    with patch.object(dashboard, 'urlopen', lambda *a, **k: (_ for _ in ()).throw(error)), \
         dashboard.app.test_client() as client:
        response = client.post('/api/device/trigger-clean')

    assert response.status_code == 409
    assert response.json == {'message': 'already pending'}


def test_proxy_returns_502_when_api_is_down():
    failure = urllib.error.URLError('refused')

    with patch.object(dashboard, 'urlopen', lambda *a, **k: (_ for _ in ()).throw(failure)), \
         dashboard.app.test_client() as client:
        response = client.get('/api/device/logs')

    assert response.status_code == 502
    assert 'error' in response.json


def test_index_returns_html():
    with dashboard.app.test_client() as client:
        response = client.get('/')
    assert response.status_code == 200
    assert b'<button' in response.data


def test_proxy_returns_502_on_connection_reset():
    failure = ConnectionResetError('reset')

    with patch.object(dashboard, 'urlopen', lambda *a, **k: (_ for _ in ()).throw(failure)), \
         dashboard.app.test_client() as client:
        response = client.get('/api/device/logs')

    assert response.status_code == 502
    assert 'error' in response.json


def test_index_uses_bootstrap():
    with dashboard.app.test_client() as client:
        response = client.get('/')
    assert b'bootstrap@5.3' in response.data
    assert b'class="container' in response.data


def test_index_has_chart_and_logs_sections():
    with dashboard.app.test_client() as client:
        response = client.get('/')
    assert b'id="chart"' in response.data
    assert b'id="logs"' in response.data
    assert b'function renderChart' in response.data
    assert b'function renderLogs' in response.data


def test_index_autoloads_chart_and_logs():
    with dashboard.app.test_client() as client:
        response = client.get('/')
    assert response.data.count(b"call('/api/device/chart')") >= 2
    assert response.data.count(b"call('/api/device/logs')") >= 2


def test_chart_area_fits_wide_chart():
    with dashboard.app.test_client() as client:
        response = client.get('/')
    assert b'max-width: 1140px' in response.data
    assert b'overflow-x:auto' in response.data


if __name__ == '__main__':
    test_index_returns_html()
    test_index_uses_bootstrap()
    test_index_has_chart_and_logs_sections()
    test_index_autoloads_chart_and_logs()
    test_chart_area_fits_wide_chart()
    test_proxy_forwards_path_query_and_post_body()
    test_proxy_preserves_api_error_status()
    test_proxy_returns_502_when_api_is_down()
    test_proxy_returns_502_on_connection_reset()
    print('proxy checks passed')
