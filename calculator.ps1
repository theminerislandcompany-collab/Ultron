$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
$expression = $env:ULTRON_MATH
if ($expression -notmatch '^[0-9.]+[+*/-][0-9.]+$') { exit 2 }
$ids = @{ '+'='plusButton'; '-'='minusButton'; '*'='multiplyButton'; '/'='divideButton'; '.'='decimalSeparatorButton' }
$buttons = @('clearButton')
foreach ($c in $expression.ToCharArray()) {
    $s = [string]$c
    if ($ids.ContainsKey($s)) { $buttons += $ids[$s] } else { $buttons += "num${s}Button" }
}
$buttons += 'equalButton'
$element = [System.Windows.Automation.AutomationElement]
$scope = [System.Windows.Automation.TreeScope]
function FindButton($window, $name) {
    $filter = [System.Windows.Automation.PropertyCondition]::new($element::AutomationIdProperty, $name)
    return $window.FindFirst($scope::Descendants, $filter)
}
Start-Process "$env:SystemRoot\System32\calc.exe"
for ($i=0; $i -lt 24; $i++) {
    Start-Sleep -Milliseconds 250
    $windows = $element::RootElement.FindAll($scope::Children, [System.Windows.Automation.Condition]::TrueCondition)
    foreach ($window in $windows) {
        $process = Get-Process -Id $window.Current.ProcessId -ErrorAction SilentlyContinue
        if ($process.ProcessName -notin @('CalculatorApp','Calculator','ApplicationFrameHost')) { continue }
        if (!(FindButton $window 'num0Button') -or !(FindButton $window 'equalButton')) { continue }
        foreach ($id in $buttons) {
            $control = FindButton $window $id
            if (!$control) { exit 3 }
            $control.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke()
            Start-Sleep -Milliseconds 55
        }
        exit 0
    }
}
exit 4
