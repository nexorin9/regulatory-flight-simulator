# Regulatory Flight Simulator - Windows PowerShell 启动脚本
# 模拟卫健委飞行检查官，生成检查问题，帮医院主动发现监管风险

# 加载环境变量
if (Test-Path .env) {
    $dotenv = Get-Content .env | ForEach-Object { $_ -split '=' , 2 }
    foreach ($entry in $dotenv) {
        if ($entry.Count -eq 2) {
            [Environment]::SetEnvironmentVariable($entry[0].Trim(), $entry[1].Trim(), "User")
        }
    }
}

# 运行 Python 启动脚本
python start.py

# 重置环境变量
$dotenv | ForEach-Object {
    if ($_.Count -eq 2) {
        [Environment]::SetEnvironmentVariable($_[0].Trim(), $null, "User")
    }
}
