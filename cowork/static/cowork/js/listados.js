// Activa DataTables en las tablas de los listados del CRUD manual.
// Va en un archivo estático porque la política CSP solo permite scripts propios.
window.addEventListener('load', function () {
    $('table.tabla-listado').DataTable({
        language: {
            search: 'Buscar:',
            lengthMenu: 'Mostrar _MENU_ registros por página',
            emptyTable: 'No se han encontrado datos.',
            zeroRecords: 'No se encontraron registros',
            info: 'Mostrando _START_ a _END_ de _TOTAL_ registros',
            infoEmpty: 'No hay registros disponibles',
            infoFiltered: '(filtrado de _MAX_ registros en total)',
            paginate: {
                first: 'Primero',
                last: 'Último',
                next: 'Siguiente',
                previous: 'Anterior'
            }
        },
        // La última columna son las acciones: no se ordena.
        columnDefs: [{ orderable: false, targets: -1 }],
        pageLength: 10
    });
});
