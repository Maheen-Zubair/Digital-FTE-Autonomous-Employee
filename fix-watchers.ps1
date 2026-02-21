# Fix Digital FTE Watchers — Run as Administrator
$py = "C:\Users\Hp\AppData\Local\Programs\Python\Python313\python.exe"
$vault = "C:\Users\Hp\3D Objects\Digital-FTE-Autonomous-Employee"
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -StartWhenAvailable

# Remove old broken tasks
Unregister-ScheduledTask -TaskName 'DigitalFTE-FileSystemWatcher' -Confirm:$false -ErrorAction SilentlyContinue
Unregister-ScheduledTask -TaskName 'DigitalFTE-GmailWatcher' -Confirm:$false -ErrorAction SilentlyContinue

# FileSystem Watcher — every 5 minutes
$a1 = New-ScheduledTaskAction -Execute $py -Argument "`"$vault\watchers\filesystem\fs_watcher.py`""
$t1 = New-ScheduledTaskTrigger -RepetitionInterval (New-TimeSpan -Minutes 5) -Once -At (Get-Date)
Register-ScheduledTask -TaskName 'DigitalFTE-FileSystemWatcher' -Action $a1 -Trigger $t1 -Settings $settings -RunLevel Highest -Force

# Gmail Watcher — every 1 minute
$a2 = New-ScheduledTaskAction -Execute $py -Argument "`"$vault\watchers\gmail\gmail_watcher.py`""
$t2 = New-ScheduledTaskTrigger -RepetitionInterval (New-TimeSpan -Minutes 1) -Once -At (Get-Date)
Register-ScheduledTask -TaskName 'DigitalFTE-GmailWatcher' -Action $a2 -Trigger $t2 -Settings $settings -RunLevel Highest -Force

Write-Host "SUCCESS: Both watchers registered and will run automatically"
Read-Host "Press Enter to close"
