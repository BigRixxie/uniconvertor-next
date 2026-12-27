# Adds the directory to PATH of the user or takes it out. The rest of PATH,
# also variables such as %USERPROFILE% in it, stays exactly as it is.
param([string]$Action, [string]$Directory)
$ErrorActionPreference = 'Stop'
$key = [Microsoft.Win32.Registry]::CurrentUser.CreateSubKey('Environment')
$exists = $key.GetValueNames() -contains 'Path'
$old = [string]$key.GetValue('Path', '', 'DoNotExpandEnvironmentNames')
$kind = if ($exists) { $key.GetValueKind('Path') } else { 'ExpandString' }
$items = @()
if ($old) { $items = @($old.Split(';') | Where-Object { $_ -ne $Directory }) }
if ($Action -eq 'add') { $items += $Directory }
$new = $items -join ';'
if ($new) { $key.SetValue('Path', $new, $kind) }
elseif ($old) { $key.DeleteValue('Path') }
$key.Close()
# tells running programs that the environment is changed
[Environment]::SetEnvironmentVariable('UC2_REFRESH', $null, 'User')
