QUERY = """
SELECT
        TRIM(UPPER(Descripcion)) AS Descripcion
        , TRIM(nroResol) AS nroResol
        , CONVERT(varchar(10), fechaResol, 103) AS FechaResol_Inicial
        , CONVERT(varchar(10), fechaVence, 103) AS FechaResol_Final
        , CONCAT(CONVERT(varchar(10), fechaResol, 103),  ' - ' , CONVERT(varchar(10), fechaVence, 103)) AS Vigencia
        , CAST(consecutivoInicial AS DECIMAL(18, 0)) AS Consecutivo_Inicial
        , CAST(consecutivoFinal AS DECIMAL(18, 0)) AS Consecutivo_Final
        , CONCAT( CAST(consecutivoInicial AS DECIMAL(18, 0)), ' - ',  CAST(consecutivoFinal AS DECIMAL(18, 0)) ) AS Rango
        , TRIM(CadenaSql) AS CadenaSQL
        , NULL AS Consecutivo_Actual
        , TRIM(Prefijo) AS Prefijo
        , NULL AS  Observacion
        , TRIM(Maquina) AS Maquina
        , TRIM(UPPER(NombreDB)) AS NombreDB
        , TRIM(usuarioAcceso) AS Usu
        , TRIM(password)        AS Pass
        FROM
                [DB_Desarrollos_Prod].[dbo].[controlResolucionFacturacion$$]
        WHERE
                EstadoResolucion = 'activa' --and NombreDB like '%JDE%'
"""