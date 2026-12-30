$ErrorActionPreference = 'Stop'
$repo = 'E:\deepseekwork\rea\tvbox-clean-config'
Set-Location $repo
$log = Join-Path $repo '.update.log'
"[{0}] start" -f (Get-Date -Format o) | Out-File $log -Append -Encoding utf8
try {
  $py = 'python'
  & $py (Join-Path $repo 'scripts\merge.py') *>> $log
  & git add merged.json *>> $log
  & git -c user.name='keni' -c user.email='keni@users.noreply.github.com' commit -m ("chore: refresh merged config " + (Get-Date -Format 'yyyy-MM-dd HH:mm')) *>> $log
  $tok = (& gh auth token).Trim()
  $url = "https://x-access-token:$tok@github.com/keniwang/tvbox-clean-config.git"
  & git -c credential.helper= push $url main:main *>> $log
  "[{0}] done" -f (Get-Date -Format o) | Out-File $log -Append -Encoding utf8
} catch {
  "[{0}] FAILED {1}" -f (Get-Date -Format o), $_ | Out-File $log -Append -Encoding utf8
  exit 1
}
