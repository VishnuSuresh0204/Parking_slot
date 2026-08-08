$root = (Get-Location).Path
if (-not (Test-Path .git)) {
    Write-Output "No .git found — initializing repository"
    git init
} else {
    Write-Output ".git exists — using existing repository"
}
$exclude_dirs = @('env','.git','__pycache__','venv','.venv')
$exclude_files = @('db.sqlite3')
Get-ChildItem -Recurse -File | Where-Object {
    $full = $_.FullName
    foreach ($d in $exclude_dirs) { if ($full -match "\\$d(\\|$)") { $false; break } }
    foreach ($f in $exclude_files) { if ($full -match "\\$f$") { $false; break } }
    $true
} | ForEach-Object {
    $rel = $_.FullName.Substring($root.Length+1)
    Write-Output "Committing: $rel"
    git add -- "$_"
    git commit -m "Add $rel" --no-verify 2>$null
    if ($LASTEXITCODE -ne 0) { Write-Output "(skipped commit for $rel - maybe unchanged)" }
}
Write-Output "Done committing files."