# app/formatear_excel.py
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.styles import PatternFill

def aplicar_formato_excel(archivo, sheet_name="Reporte", nombre_tabla="ReporteTabla", estilo_tabla="TableStyleMedium9", columna_alerta="Observaciones"):
    """
    Ajusta ancho de columnas, aplica formato de tabla y resalta filas con alerta.
    
    Parámetros:
        archivo (str): Ruta del archivo Excel.
        sheet_name (str): Nombre de la hoja a formatear.
        nombre_tabla (str): Nombre de la tabla de Excel.
        estilo_tabla (str): Estilo de tabla (OpenPyXL).
        columna_alerta (str): Nombre de la columna que disparará el color.
        color_alerta (str): Color hexadecimal para resaltar filas (default: amarillo).
    """
    # Abrir archivo
    wb = load_workbook(archivo)
    ws = wb[sheet_name]

    # Ajustar ancho de columnas según contenido
    for col in ws.columns:
        max_length = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            try:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            except:
                pass
        ws.column_dimensions[col_letter].width = max_length + 2

    # Aplicar formato de tabla
    tab = Table(displayName=nombre_tabla, ref=ws.dimensions)
    style = TableStyleInfo(
        name=estilo_tabla,
        showFirstColumn=False,
        showLastColumn=False,
        showRowStripes=True,
        showColumnStripes=False
    )
    tab.tableStyleInfo = style
    ws.add_table(tab)

    # ----------------------------
    # Resaltar filas según columna_alerta
    # ----------------------------
    # Obtener índice de la columna_alerta
    headers = [cell.value for cell in ws[1]]
    if columna_alerta not in headers:
        raise ValueError(f"La columna '{columna_alerta}' no existe en la hoja.")
    
    col_idx = headers.index(columna_alerta) + 1  # openpyxl es 1-based
   
    fill_alerta1 = PatternFill(start_color="F54927", end_color="F54927", fill_type="solid")
    fill_alerta2 = PatternFill(start_color="0992D6", end_color="0992D6", fill_type="solid")
    fill_alerta3 = PatternFill(start_color="C2D500", end_color="C2D500", fill_type="solid")   

    colores_por_mensaje = {
    "Rango y fecha próximos a vencerse": fill_alerta1,
    "Rango próximo a vencer": fill_alerta1,
    "Fecha próxima a vencer": fill_alerta1,
    "Error al inspeccionar Consecutivo": fill_alerta2
}

    # Recorrer filas y resaltar si hay valor en columna_alerta
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        cell = row[col_idx - 1]  # celda Observaciones

        if cell.value in colores_por_mensaje:
            fill = colores_por_mensaje[cell.value]
            for c in row:
                c.fill = fill

    # Guardar cambios
    wb.save(archivo)
    print(f"Formato aplicado al archivo {archivo}, filas con alerta resaltadas.")
