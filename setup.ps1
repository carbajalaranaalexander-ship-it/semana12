# setup.ps1 - Script de configuración automática
Write-Host "=== CONFIGURANDO PYTHON Y PROYECTO ===" -ForegroundColor Cyan

# 1. Verificar Python
Write-Host "`n1. Verificando instalación de Python..." -ForegroundColor Yellow

$pythonCommands = @("python", "python3", "py")
$pythonFound = $false
$pythonCmd = ""

foreach ($cmd in $pythonCommands) {
    try {
        $version = & $cmd --version 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "  ✓ Python encontrado: $version (comando: $cmd)" -ForegroundColor Green
            $pythonFound = $true
            $pythonCmd = $cmd
            break
        }
    } catch {
        # Continuar con el siguiente comando
    }
}

if (-not $pythonFound) {
    Write-Host "  ✗ Python NO encontrado. Por favor instala Python desde:" -ForegroundColor Red
    Write-Host "    - https://www.python.org/downloads/" -ForegroundColor Yellow
    Write-Host "    - O desde la Microsoft Store" -ForegroundColor Yellow
    Write-Host "  Recuerda marcar 'Add Python to PATH' durante la instalación." -ForegroundColor Yellow
    exit 1
}

# 2. Crear entorno virtual
Write-Host "`n2. Creando entorno virtual..." -ForegroundColor Yellow
if (Test-Path "venv") {
    Write-Host "  - El entorno virtual ya existe" -ForegroundColor Gray
} else {
    & $pythonCmd -m venv venv
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✓ Entorno virtual creado" -ForegroundColor Green
    } else {
        Write-Host "  ✗ Error al crear el entorno virtual" -ForegroundColor Red
        exit 1
    }
}

# 3. Activar entorno virtual
Write-Host "`n3. Activando entorno virtual..." -ForegroundColor Yellow
if (Test-Path "venv\Scripts\activate.ps1") {
    & .\venv\Scripts\activate.ps1
    Write-Host "  ✓ Entorno virtual activado" -ForegroundColor Green
} else {
    Write-Host "  ✗ Error: No se encuentra activate.ps1" -ForegroundColor Red
    Write-Host "  Intentando con activate.bat..." -ForegroundColor Yellow
    if (Test-Path "venv\Scripts\activate.bat") {
        & .\venv\Scripts\activate.bat
        Write-Host "  ✓ Entorno virtual activado (batch)" -ForegroundColor Green
    } else {
        Write-Host "  ✗ No se puede activar el entorno virtual" -ForegroundColor Red
        exit 1
    }
}

# 4. Instalar dependencias
Write-Host "`n4. Instalando dependencias..." -ForegroundColor Yellow
if (Test-Path "requirements.txt") {
    & $pythonCmd -m pip install -r requirements.txt
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✓ Dependencias instaladas" -ForegroundColor Green
    } else {
        Write-Host "  ✗ Error al instalar dependencias" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "  ✗ requirements.txt no encontrado" -ForegroundColor Red
    exit 1
}

# 5. Crear migraciones
Write-Host "`n5. Creando migraciones..." -ForegroundColor Yellow
& $pythonCmd manage.py makemigrations core
if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✓ Migraciones creadas" -ForegroundColor Green
} else {
    Write-Host "  ✗ Error al crear migraciones" -ForegroundColor Red
    exit 1
}

# 6. Aplicar migraciones
Write-Host "`n6. Aplicando migraciones..." -ForegroundColor Yellow
& $pythonCmd manage.py migrate
if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✓ Migraciones aplicadas" -ForegroundColor Green
} else {
    Write-Host "  ✗ Error al aplicar migraciones" -ForegroundColor Red
    exit 1
}

Write-Host "`n=== CONFIGURACIÓN COMPLETADA ===" -ForegroundColor Cyan
Write-Host "Ahora ejecuta estos comandos:" -ForegroundColor White
Write-Host "1. .\venv\Scripts\activate (activar entorno virtual)" -ForegroundColor Magenta
Write-Host "2. $pythonCmd manage.py createsuperuser (crear admin)" -ForegroundColor Magenta
Write-Host "3. $pythonCmd manage.py runserver (iniciar servidor)" -ForegroundColor Magenta