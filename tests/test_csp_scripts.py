"""La política CSP (script-src 'self') bloquea los scripts en línea: deben ir en archivos estáticos."""

import re
from pathlib import Path

from django.contrib.staticfiles import finders
from django.test import SimpleTestCase

PLANTILLAS = Path(__file__).resolve().parent.parent / 'cowork' / 'templates'


class ScriptsCompatiblesConCSPTests(SimpleTestCase):
    def test_ninguna_plantilla_tiene_scripts_en_linea(self):
        for plantilla in sorted(PLANTILLAS.rglob('*.html')):
            html = plantilla.read_text(encoding='utf-8')
            with self.subTest(plantilla=plantilla.name):
                for etiqueta in re.findall(r'<script\b[^>]*>', html):
                    self.assertIn('src=', etiqueta, 'El navegador no ejecuta scripts en línea con esta CSP.')
                self.assertIsNone(re.search(r'\son(click|change|submit|load)=', html))

    def test_los_listados_con_filtro_de_fechas_cargan_su_script(self):
        for nombre in ('lista_reservas', 'lista_usuarios'):
            with self.subTest(listado=nombre):
                html = (PLANTILLAS / 'cowork' / f'{nombre}.html').read_text(encoding='utf-8')
                self.assertIn(f"cowork/js/{nombre}.js", html)
                ruta = finders.find(f'cowork/js/{nombre}.js')
                self.assertIsNotNone(ruta)
                script = Path(ruta).read_text(encoding='utf-8')
                # searching: false apagaría también el filtro por fechas (ext.search).
                self.assertIsNone(re.search(r'^\s*searching:\s*false', script, re.M))
                self.assertIn("$('#buscar-filtro-fechas')", script)
