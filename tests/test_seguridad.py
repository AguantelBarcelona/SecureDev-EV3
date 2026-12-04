"""Regresiones defensivas del laboratorio."""
import re
from werkzeug.security import generate_password_hash
import app as modulo


def test_entrada_html():
    with modulo.app.test_client() as c:
        r = c.get('/hello', query_string={'name': '<b>prueba</b>'})
        assert b'&lt;b&gt;' in r.data
        assert b'<b>prueba</b>' not in r.data
        assert r.headers['X-Content-Type-Options'] == 'nosniff'
        assert r.headers['X-Frame-Options'] == 'DENY'
        assert 'frame-ancestors' in r.headers['Content-Security-Policy']


def test_busqueda_literal():
    with modulo.app.test_client() as c:
        r = c.get('/alumnos/buscar', query_string={'nombre': "O'Connor"})
        assert r.status_code == 200
        assert r.get_json() == []


def test_csrf_y_limite(monkeypatch):
    monkeypatch.setattr(modulo, 'INTENTOS', {})
    monkeypatch.setattr(modulo, 'ADMIN_CLAVE_HASH', generate_password_hash('clave temporal de prueba'))
    with modulo.app.test_client() as c:
        assert c.post('/login', data={'usuario': 'admin', 'clave': 'incorrecta'}).status_code == 403
        token = re.search(r'name="csrf_token" value="([^"]+)"', c.get('/').text).group(1)
        datos = {'usuario': 'admin', 'csrf_token': token, 'clave': 'clave temporal de prueba'}
        assert c.post('/login', data=datos).status_code == 200
        datos['clave'] = 'incorrecta'
        for _ in range(5):
            assert c.post('/login', data=datos).status_code == 401
        assert c.post('/login', data=datos).status_code == 429
