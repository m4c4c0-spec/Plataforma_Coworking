"""Requisitos de forms.py: ModelForm, campos explícitos y widgets con atributos HTML."""

import inspect

from django import forms
from django.test import SimpleTestCase

from cowork import forms as formularios, models, views


def formularios_de_modelo():
    return [
        clase for _, clase in inspect.getmembers(formularios, inspect.isclass)
        if issubclass(clase, forms.ModelForm) and clase.__module__ == formularios.__name__
    ]


class RequisitosFormulariosTests(SimpleTestCase):
    def test_crear_y_editar_usan_modelform(self):
        for nombre in ('UsuarioForm', 'SedeForm', 'TipoEspacioForm', 'EspacioForm', 'SalaForm', 'ReservaForm', 'RegistroForm'):
            with self.subTest(formulario=nombre):
                self.assertTrue(issubclass(getattr(formularios, nombre), forms.ModelForm))

    def test_los_campos_se_declaran_de_forma_explicita(self):
        for clase in formularios_de_modelo():
            with self.subTest(formulario=clase.__name__):
                campos = clase._meta.fields
                self.assertIsInstance(campos, (list, tuple))
                self.assertTrue(campos)
                self.assertIsNone(clase._meta.exclude)

    def test_cada_campo_del_modelo_tiene_widget_con_atributos_html(self):
        for clase in formularios_de_modelo():
            for campo in clase._meta.fields:
                with self.subTest(formulario=clase.__name__, campo=campo):
                    self.assertIn(campo, clase._meta.widgets or {})
                    widget = clase.base_fields[campo].widget
                    self.assertIn(widget.attrs.get('class'), ('form-control', 'form-select', 'form-check-input'))
                    if isinstance(widget, forms.Textarea):
                        self.assertEqual(widget.attrs.get('rows'), 3)
                    if isinstance(widget, (forms.Textarea, forms.TextInput)) and not isinstance(widget, forms.DateTimeInput):
                        self.assertTrue(widget.attrs.get('placeholder'))

    def test_clases_de_bootstrap_segun_el_tipo_de_control(self):
        campos = formularios.EspacioForm.base_fields
        self.assertEqual(campos['sede'].widget.attrs['class'], 'form-select')
        self.assertEqual(campos['nombre'].widget.attrs['class'], 'form-control')
        self.assertEqual(formularios.SedeForm.base_fields['activa'].widget.attrs['class'], 'form-check-input')
        html = str(formularios.SedeForm()['nombre'])
        self.assertIn('class="form-control"', html)
        self.assertIn('placeholder="Nombre de la sede..."', html)

    def test_separacion_de_responsabilidades(self):
        # Los formularios viven en forms.py; ni los modelos ni las vistas definen formularios.
        for modulo in (models, views):
            propios = [
                clase.__name__ for _, clase in inspect.getmembers(modulo, inspect.isclass)
                if issubclass(clase, forms.BaseForm) and clase.__module__ == modulo.__name__
            ]
            with self.subTest(modulo=modulo.__name__):
                self.assertEqual(propios, [])
