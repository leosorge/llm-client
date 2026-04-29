# create_repo.ps1 — push llm-client su GitHub (repo gia' esistente)

param(
    [Parameter(Mandatory=$true)]
    [string]$Token
)

$repo  = "llm-client"
$owner = "leosorge"

# Trova git: PATH, GitHub Desktop, o Git for Windows
$gitExe = Get-Command git -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source
if (-not $gitExe) {
    $candidates = @(
        "$env:LOCALAPPDATA\GitHubDesktop\app-*\resources\app\git\cmd\git.exe",
        "$env:LOCALAPPDATA\GitHub\PortableGit_*\cmd\git.exe",
        "C:\Program Files\Git\cmd\git.exe",
        "C:\Program Files (x86)\Git\cmd\git.exe"
    )
    foreach ($pattern in $candidates) {
        $found = Resolve-Path $pattern -ErrorAction SilentlyContinue | Select-Object -Last 1
        if ($found) { $gitExe = $found.Path; break }
    }
}
if (-not $gitExe) {
    Write-Host "ERRORE: git non trovato. Installa Git for Windows da https://git-scm.com" -ForegroundColor Red
    exit 1
}
Write-Host "Uso git: $gitExe" -ForegroundColor DarkGray

# Pulisce eventuale .git rotto e reinizializza
if (Test-Path ".git") { Remove-Item -Recurse -Force ".git" }
& $gitExe init
& $gitExe config user.email "leo.sorge@gmail.com"
& $gitExe config user.name "Leo Sorge"
& $gitExe checkout -b main
& $gitExe add .
& $gitExe commit -m "feat: initial llm_client package"
& $gitExe remote add origin "https://$Token@github.com/$owner/$repo.git"
& $gitExe push -u origin main

Write-Host ""
Write-Host "Fatto! Pacchetto disponibile su:" -ForegroundColor Green
Write-Host "  https://github.com/$owner/$repo" -ForegroundColor Yellow
Write-Host ""
Write-Host "Aggiungi a requirements.txt degli altri repo:" -ForegroundColor Cyan
Write-Host "  git+https://github.com/$owner/$repo.git" -ForegroundColor White
