from drf_yasg.generators import OpenAPISchemaGenerator
from drf_yasg.inspectors import SwaggerAutoSchema

# Prefijos de la API REST. Las pantallas HTML (/sedes/, /reservas/, ...) también son ViewSets,
# pero no forman parte de la API, así que se dejan fuera de Swagger y ReDoc.
PREFIJOS_API = ('/cowork/', '/api/mysql/')


class GeneradorEsquemaCowork(OpenAPISchemaGenerator):
    """Genera el esquema OpenAPI solo con los endpoints de la API REST."""

    def get_endpoints(self, request):
        endpoints = super().get_endpoints(request)
        return {
            ruta: datos for ruta, datos in endpoints.items()
            # '{format}' son las variantes .json/.api que agrega el router: repiten el mismo endpoint.
            if ruta.startswith(PREFIJOS_API) and '{format}' not in ruta
        }


class EsquemaOperacionCowork(SwaggerAutoSchema):
    """Agrupa los endpoints por recurso: 'sedes', 'reservas', ... y 'MySQL · sedes' para /api/mysql/."""

    def get_tags(self, operation_keys=None):
        partes = self.path.strip('/').split('/')
        if partes[:2] == ['api', 'mysql'] and len(partes) > 2:
            return [f'MySQL (SQLAlchemy) · {partes[2]}']
        if partes[0] == 'cowork' and len(partes) > 1:
            return [partes[1]]
        return super().get_tags(operation_keys)
