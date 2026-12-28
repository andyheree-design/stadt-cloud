param([string]$Test = '', [int]$Stunden = 8)
# Pomocnik LIVE Studio: klika i pisze WYLACZNIE w oknach procesu "TikTok LIVE Studio". Uruchamiany z prawami administratora dopiero po "Ja" uzytkownika w pytaniu Windows.
# Nie umie nic wiecej: zadnych polecen systemu, plikow ani innych programow. Znika sam po $Stunden h albo gdy LIVE Studio jest zamkniete ponad 10 min.
$admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
$ZIEL = 'TikTok LIVE Studio'; if ($Test -and -not $admin) { $ZIEL = $Test }
Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System; using System.Runtime.InteropServices;
public class W { [StructLayout(LayoutKind.Sequential)] public struct R { public int L,T,Rr,B; } [StructLayout(LayoutKind.Sequential)] public struct P { public int X,Y; }
[DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out R r);
[DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
[DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
[DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
[DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr h);
[DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint p);
[DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
[DllImport("user32.dll")] public static extern IntPtr WindowFromPoint(P p);
[DllImport("user32.dll")] public static extern void mouse_event(uint f, uint x, uint y, uint d, UIntPtr e);
[DllImport("user32.dll")] public static extern void keybd_event(byte k, byte s, uint f, UIntPtr e);
[DllImport("user32.dll")] public static extern bool SetProcessDPIAware(); }
"@
[void][W]::SetProcessDPIAware(); $Z = [UIntPtr]::Zero
function Test-Ziel($h) { $q = [uint32]0; [void][W]::GetWindowThreadProcessId($h, [ref]$q); (Get-Process -Id $q -ErrorAction SilentlyContinue).ProcessName -eq $ZIEL }
function Get-Fenster { (Get-Process $ZIEL -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1).MainWindowHandle }
function Set-Vorn($h) { for ($i = 0; $i -lt 4 -and -not (Test-Ziel ([W]::GetForegroundWindow())); $i++) { [W]::keybd_event(0x12,0,0,$Z); Start-Sleep -Milliseconds 40; [void][W]::ShowWindow($h, 5); [void][W]::BringWindowToTop($h); [void][W]::SetForegroundWindow($h); [W]::keybd_event(0x12,0,2,$Z); Start-Sleep -Milliseconds 500 }; Test-Ziel ([W]::GetForegroundWindow()) }
function Send-Taste([byte[]]$k) { foreach ($x in $k) { [W]::keybd_event($x,0,0,$Z) }; [array]::Reverse($k); foreach ($x in $k) { [W]::keybd_event($x,0,2,$Z) }; Start-Sleep -Milliseconds 150 }
$TASTEN = @{ alles = 0x11,0x41; einf = 0x11,0x56; esc = ,0x1B; tab = ,0x09; entf = ,0x2E; ende = ,0x23 }
function Invoke-Befehl($b) {
  if ($b.was -eq 'ping') { return "ok admin=$admin ziel=$ZIEL" }
  if ($b.was -eq 'ende') { return 'ende' }
  $h = Get-Fenster; if (-not $h) { return 'FEHLER: okna LIVE Studio nie ma' }
  if (-not (Set-Vorn $h)) { $v = [uint32]0; [void][W]::GetWindowThreadProcessId([W]::GetForegroundWindow(), [ref]$v); return "FEHLER: okno nie wyszlo na wierzch, z przodu: $((Get-Process -Id $v -ErrorAction SilentlyContinue).ProcessName)" }
  if ($b.was -eq 'taste') { if (-not $TASTEN.ContainsKey([string]$b.taste)) { return 'FEHLER: klawisz niedozwolony' }; Send-Taste $TASTEN[[string]$b.taste]; return 'ok' }
  if ($b.was -eq 'text') { [Windows.Forms.Clipboard]::SetDataObject([string]$b.text, $true, 10, 100); if (-not (Test-Ziel ([W]::GetForegroundWindow()))) { return 'FEHLER: inne okno' }; Send-Taste $TASTEN.alles; Send-Taste $TASTEN.einf; return 'ok' }
  if ($b.was -in 'klick','rechts','rad') {
    $r = New-Object W+R; [void][W]::GetWindowRect($h, [ref]$r); $w = $r.Rr - $r.L; $hh = $r.B - $r.T; $x = [int]$b.x; $y = [int]$b.y
    if ($b.was -ne 'rad' -and $x -gt $w * 0.56 -and $x -lt $w * 0.74 -and $y -gt $hh * 0.9 -and $b.live -ne (Get-Date -Format 'yyyy-MM-dd')) { return 'GESPERRT: przycisk LIVE gehen' }
    $q = New-Object W+P; $q.X = $r.L + $x; $q.Y = $r.T + $y; if (-not (Test-Ziel ([W]::WindowFromPoint($q)))) { return 'FEHLER: w tym miejscu jest inny program' }
    [void][W]::SetCursorPos($q.X, $q.Y); Start-Sleep -Milliseconds 150
    if ($b.was -eq 'rad') { [W]::mouse_event(0x800,0,0,[BitConverter]::ToUInt32([BitConverter]::GetBytes([int]$b.n * 120),0),$Z) } elseif ($b.was -eq 'rechts') { [W]::mouse_event(8,0,0,0,$Z); [W]::mouse_event(16,0,0,0,$Z) } else { [W]::mouse_event(2,0,0,0,$Z); [W]::mouse_event(4,0,0,0,$Z) }
    return "ok $w x $hh" }
  'FEHLER: nieznane polecenie' }
$ich = [Security.Principal.WindowsIdentity]::GetCurrent().User; $sec = New-Object IO.Pipes.PipeSecurity
$sec.AddAccessRule((New-Object IO.Pipes.PipeAccessRule($ich, 'FullControl', 'Allow'))); $bis = (Get-Date).AddHours($Stunden); $gesehen = Get-Date
while ((Get-Date) -lt $bis) {
  $s = New-Object IO.Pipes.NamedPipeServerStream('stadt-live-studio','InOut',1,'Byte','Asynchronous',65536,65536,$sec)
  try { $a = $s.BeginWaitForConnection($null,$null)
    while (-not $a.AsyncWaitHandle.WaitOne(15000)) { if (Get-Fenster) { $gesehen = Get-Date }; if (((Get-Date) - $gesehen).TotalMinutes -gt 10 -or (Get-Date) -gt $bis) { exit } }
    $s.EndWaitForConnection($a); $e = New-Object IO.StreamReader($s, [Text.Encoding]::UTF8); $o = New-Object IO.StreamWriter($s, (New-Object Text.UTF8Encoding($false))); $gesehen = Get-Date
    try { $ant = Invoke-Befehl ($e.ReadLine() | ConvertFrom-Json) } catch { $ant = "FEHLER: $($_.Exception.Message)" }
    $o.WriteLine($ant); $o.Flush(); $s.WaitForPipeDrain(); if ($ant -eq 'ende') { exit } } catch {} finally { $s.Dispose() } }
