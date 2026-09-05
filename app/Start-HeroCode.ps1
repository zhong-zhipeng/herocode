$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)
Set-Location -LiteralPath $PSScriptRoot

function Invoke-ProjectCommand {
    param([string]$Program, [string[]]$ArgumentList)
    $logDir = Join-Path $PSScriptRoot '.herocode'
    New-Item -ItemType Directory -Path $logDir -Force | Out-Null
    $outLog = Join-Path $logDir 'launcher.stdout.log'
    $errLog = Join-Path $logDir 'launcher.stderr.log'
    $quotedArguments = ($ArgumentList | ForEach-Object { '"' + $_.Replace('"', '\"') + '"' }) -join ' '
    $process = Start-Process -FilePath $Program -ArgumentList $quotedArguments -WorkingDirectory $PSScriptRoot -WindowStyle Hidden -RedirectStandardOutput $outLog -RedirectStandardError $errLog -PassThru -Wait
    foreach ($logPath in @($outLog, $errLog)) {
        if (Test-Path -LiteralPath $logPath) {
            $message = [IO.File]::ReadAllText($logPath)
            if ($message) { Write-Host $message }
        }
    }
    return $process.ExitCode
}

function Invoke-Checked {
    param([string]$Program, [string[]]$ArgumentList)
    $exitCode = Invoke-ProjectCommand -Program $Program -ArgumentList $ArgumentList
    if ($exitCode -ne 0) { throw ('命令执行失败，退出码：' + $exitCode) }
}

try {
    $python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $python)) {
        $basePython = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python313\python.exe'
        if (-not (Test-Path -LiteralPath $basePython)) {
            $candidate = Get-Command python.exe -ErrorAction SilentlyContinue
            if (-not $candidate) { throw '未找到 Python，请安装 Python 3.11 或以上版本。' }
            $basePython = $candidate.Source
        }
        Invoke-Checked -Program $basePython -ArgumentList @('-c', 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)')
        Write-Host '首次启动：正在创建项目环境……' -ForegroundColor Cyan
        Invoke-Checked -Program $basePython -ArgumentList @('-m', 'venv', '.venv')
    }

    $probeCode = Invoke-ProjectCommand -Program $python -ArgumentList @('-c', "import importlib.util as u; exit(0 if all(u.find_spec(n) for n in 'textual anthropic openai yaml pydantic mcp httpx websockets'.split()) else 1)")
    if ($probeCode -ne 0) {
        Write-Host '正在安装项目依赖，请等待完成……' -ForegroundColor Cyan
        Invoke-Checked -Program $python -ArgumentList @('-m', 'pip', 'install', '-e', '.')
    }

    $configDir = Join-Path $PSScriptRoot '.herocode'
    $configPath = Join-Path $configDir 'config.yaml'
    $localConfig = Join-Path $configDir 'config.local.yaml'
    $userConfig = Join-Path ([Environment]::GetFolderPath('UserProfile')) '.herocode\config.yaml'
    if (-not ((Test-Path -LiteralPath $configPath) -or (Test-Path -LiteralPath $localConfig) -or (Test-Path -LiteralPath $userConfig))) {
        Write-Host ''
        Write-Host '首次配置模型服务（以后启动无需重复填写）' -ForegroundColor Cyan
        Write-Host '1. OpenAI 兼容接口 /chat/completions（默认）'
        Write-Host '2. Anthropic Messages 接口'
        Write-Host '3. OpenAI Responses 接口 /responses'
        $choice = Read-Host '选择接口类型 [回车选择 1]'
        switch ($choice.Trim()) {
            ''  { $protocol = 'openai-compat' }
            '1' { $protocol = 'openai-compat' }
            '2' { $protocol = 'anthropic' }
            '3' { $protocol = 'openai' }
            default { throw '接口类型请输入 1、2 或 3，重新双击后可再次配置。' }
        }
        $baseUrl = (Read-Host '服务商提供的 API Base URL').Trim()
        $uri = $null
        if (-not [Uri]::TryCreate($baseUrl, [UriKind]::Absolute, [ref]$uri)) { throw 'API 地址格式不正确。' }
        if ($uri.Scheme -notin @('https', 'http')) { throw 'API 地址必须以 https:// 或 http:// 开头。' }
        $model = (Read-Host '模型 ID（填写服务商提供的准确名称）').Trim()
        if ([string]::IsNullOrWhiteSpace($model)) { throw '模型 ID 不能为空。' }
        $secureKey = Read-Host 'API Key（输入时隐藏）' -AsSecureString
        $apiKey = (New-Object System.Net.NetworkCredential('', $secureKey)).Password
        if ([string]::IsNullOrWhiteSpace($apiKey)) { throw 'API Key 不能为空。' }
        $configLines = @(
            'providers:',
            '  - name: my-model',
            ('    protocol: ' + $protocol),
            ('    base_url: ' + (ConvertTo-Json -InputObject $baseUrl -Compress)),
            ('    model: ' + (ConvertTo-Json -InputObject $model -Compress)),
            ('    api_key: ' + (ConvertTo-Json -InputObject $apiKey -Compress)),
            '    thinking: false',
            '',
            'permission_mode: default',
            'mcp_servers: []',
            'teammate_mode: in-process',
            'enable_coordinator_mode: false'
        )
        New-Item -ItemType Directory -Path $configDir -Force | Out-Null
        [IO.File]::WriteAllText($configPath, ($configLines -join [Environment]::NewLine) + [Environment]::NewLine, (New-Object System.Text.UTF8Encoding($false)))
        $apiKey = $null
        $secureKey = $null
        Write-Host '模型配置已保存。' -ForegroundColor Green
    }

    $webUrl = 'http://127.0.0.1:18888/'
    function Get-HeroCodePage {
        try {
            $response = Invoke-WebRequest -Uri $webUrl -UseBasicParsing -TimeoutSec 2
            if ($response.StatusCode -eq 200) { return $response.Content }
        } catch {}
        return $null
    }

    $page = Get-HeroCodePage
    if ($page -match 'id="model-select"') {
        Start-Process $webUrl
        exit 0
    }
    if ($page -match '<title>HeroCode Remote</title>') {
        # Only replace the legacy server started by this checkout's Python.
        $listeners = @(Get-NetTCPConnection -LocalPort 18888 -State Listen -ErrorAction Stop |
            Select-Object -ExpandProperty OwningProcess -Unique)
        if ($listeners.Count -ne 1) { throw '无法确认旧版网页进程的归属。' }
        $owner = Get-CimInstance Win32_Process -Filter ('ProcessId=' + $listeners[0])
        $parent = Get-CimInstance Win32_Process -Filter ('ProcessId=' + $owner.ParentProcessId)
        $remoteCommand = '(?i)-m\s+herocode\s+--remote(?:\s|$)'
        $owned = $owner.CommandLine -match $remoteCommand -and (
            $owner.ExecutablePath -eq $python -or
            ($parent.ExecutablePath -eq $python -and $parent.CommandLine -match $remoteCommand)
        )
        if (-not $owned) { throw '18888 端口上的旧版 HeroCode 并非由当前项目启动，请先关闭它。' }
        Stop-Process -Id $owner.ProcessId -ErrorAction Stop
        Wait-Process -Id $owner.ProcessId -Timeout 5 -ErrorAction SilentlyContinue
        if ($parent.ExecutablePath -eq $python) {
            Wait-Process -Id $parent.ProcessId -Timeout 5 -ErrorAction SilentlyContinue
        }
    }

    New-Item -ItemType Directory -Path $configDir -Force | Out-Null
    $stdoutLog = Join-Path $configDir 'web.stdout.log'
    $stderrLog = Join-Path $configDir 'web.stderr.log'
    Write-Host '正在启动 HeroCode 网页版……' -ForegroundColor Green
    $webProcess = Start-Process -FilePath $python -ArgumentList @('-m', 'herocode', '--remote') -WorkingDirectory $PSScriptRoot -WindowStyle Hidden -RedirectStandardOutput $stdoutLog -RedirectStandardError $stderrLog -PassThru
    $ready = $false
    for ($attempt = 0; $attempt -lt 45; $attempt++) {
        if ((Get-HeroCodePage) -match 'id="model-select"') { $ready = $true; break }
        $webProcess.Refresh()
        if ($webProcess.HasExited) { throw ('网页服务启动失败，请查看日志：' + $stderrLog) }
        Start-Sleep -Milliseconds 700
    }
    if (-not $ready) { throw ('网页服务尚未就绪，请查看日志：' + $stderrLog) }
    Start-Process $webUrl
    exit 0
} catch {
    Write-Host ''
    Write-Host ('启动未完成：' + $_.Exception.Message) -ForegroundColor Red
    exit 1
}
