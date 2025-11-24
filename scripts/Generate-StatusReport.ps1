$SourceFile = ".\index.html" 
$ReportPath = ".\reports\BaseLine_Status_Report_$(Get-Date -Format 'yyyyMMdd_HHmm').txt"


If (-not (Test-Path ".\reports")) {
    New-Item -Path ".\reports" -ItemType Directory | Out-Null
}

Write-Host "--- SGC/ACS: Generador de Reporte de Línea Base ---"
Write-Host "Leyendo datos del archivo fuente: $SourceFile"



try {
  
    $Content = Get-Content $SourceFile -ErrorAction Stop
    $TaskLine = $Content | Select-String -Pattern "let tasks = \[" | Select-Object -First 1

    if ($TaskLine) {
        
        $TasksRaw = $TaskLine.ToString().Trim().Replace('let tasks = ', '').TrimEnd(';');
        
       
        $TotalTasks = ($TasksRaw.Split("},{").Count)
        $CompletedTasks = ($TasksRaw | Select-String -Pattern "isCompleted: true").Count
    } else {
        $TotalTasks = 0
        $CompletedTasks = 0
        Write-Warning "Advertencia: No se encontraron datos de tareas en el archivo fuente."
    }
}
catch {
    Write-Error "Error al leer o procesar el archivo: $($_.Exception.Message)"
    exit 1
}

$PendingTasks = $TotalTasks - $CompletedTasks
$CompletionRate = [Math]::Round(($CompletedTasks / $TotalTasks) * 100, 2)


Write-Host "Generando reporte..."


$ReportContent = @()
$ReportContent += "=========================================================="
$ReportContent += "  REPORTE DE ESTADO DE LÍNEA BASE (GENERADO POR SCRIPT)"
$ReportContent += "=========================================================="
$ReportContent += "Fecha de Generación: $(Get-Date)"
$ReportContent += "Fuente de Datos: $SourceFile (Simulado)"
$ReportContent += ""
$ReportContent += "--- Métricas de Elementos de Configuración (EC) ---"
$ReportContent += "Total de Elementos de Configuración (ECs): $TotalTasks"
$ReportContent += "ECs Aprobadas (En Línea Base): $CompletedTasks"
$ReportContent += "ECs Pendientes (En Desarrollo/Revisión): $PendingTasks"
$ReportContent += "Tasa de Aprobación de la Línea Base: $CompletionRate%"
$ReportContent += ""
$ReportContent += 
$ReportContent += 

$ReportContent | Out-File $ReportPath -Encoding UTF8

Write-Host "Éxito: Reporte generado en $ReportPath"
Write-Host "--- FIN DEL PROCESO ---"