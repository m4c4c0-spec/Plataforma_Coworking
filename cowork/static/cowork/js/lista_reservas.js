// DataTables y filtro por fechas del listado de reservas.
// Va en un archivo estático porque la política CSP (script-src 'self') bloquea los scripts en línea.
window.addEventListener('load', function () {
    // Filtro personalizado por rango de fecha de inicio (columna 3).
    // Compara el valor epoch del atributo data-order de cada celda.
    $.fn.dataTable.ext.search.push(function (settings, data, dataIndex) {
        if (settings.nTable.id !== 'tabla-reservas') {
            return true;
        }
        var desde = $('#filtro-desde').val();
        var hasta = $('#filtro-hasta').val();
        if (!desde && !hasta) {
            return true;
        }
        var tabla = settings.oInstance.api();
        var celda = tabla.cell(dataIndex, 3).node();
        if (!celda || !celda.getAttribute('data-order')) {
            return false;
        }
        var fecha = new Date(parseFloat(celda.getAttribute('data-order')) * 1000);
        if (desde && fecha < new Date(desde + 'T00:00:00')) {
            return false;
        }
        if (hasta && fecha > new Date(hasta + 'T23:59:59')) {
            return false;
        }
        return true;
    });

    var tabla = $('#tabla-reservas').DataTable({
        // Oculta el buscador global de texto: la busqueda es solo por fechas de inicio.
        // No se usa searching: false porque tambien apaga el filtro por fechas de arriba.
        layout: { topEnd: null },
        language: {
            emptyTable: 'No hay reservas registradas.',
            lengthMenu: 'Mostrar _MENU_ reservas por página',
            zeroRecords: 'No se encontraron reservas en el rango de fechas',
            info: 'Mostrando _START_ a _END_ de _TOTAL_ reservas',
            infoEmpty: 'No hay reservas disponibles',
            infoFiltered: '(filtrado de _MAX_ registros en total)',
            paginate: {
                first: 'Primero',
                last: 'Último',
                next: 'Siguiente',
                previous: 'Anterior'
            }
        },
        order: [[3, 'asc']],
        columnDefs: [
            { orderable: false, targets: [0, 7] },
            { type: 'num', targets: [3, 4] }
        ],
        pageLength: 10
    });

    // Aplicar el filtro al presionar el boton "Buscar".
    $('#buscar-filtro-fechas').on('click', function () {
        tabla.draw();
    });
    $('#limpiar-filtro-fechas').on('click', function () {
        $('#filtro-desde, #filtro-hasta').val('');
        tabla.draw();
    });
});
