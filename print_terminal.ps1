# Captura a janela de terminal inteira (pela titulo) via PrintWindow e salva o PNG.
# Sem recorte (a janela ja e dimensionada pro tamanho do cartao). Built-ins do Windows; sem PIL.
# Uso: print_terminal.ps1 <png> <DelayMs> <TitleMatch> <CloseAfter>
param(
  [string]$OutPath = "$env:USERPROFILE\Desktop\ia-rats_card.png",
  [int]$DelayMs = 0,
  [string]$TitleMatch = "",
  [int]$CloseAfter = 1
)
if ($DelayMs -gt 0) { Start-Sleep -Milliseconds $DelayMs }
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Text;
using System.Runtime.InteropServices;
public class Win {
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern int GetWindowTextLength(IntPtr h);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint flags);
  [DllImport("user32.dll")] public static extern IntPtr PostMessage(IntPtr h, uint msg, IntPtr w, IntPtr l);
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr l);
  public static IntPtr FindByTitle(string needle) {
    IntPtr found = IntPtr.Zero;
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      if (!IsWindowVisible(h)) return true;
      int len = GetWindowTextLength(h);
      if (len == 0) return true;
      StringBuilder sb = new StringBuilder(len + 1);
      GetWindowText(h, sb, sb.Capacity);
      if (sb.ToString().Contains(needle)) { found = h; return false; }
      return true;
    }, IntPtr.Zero);
    return found;
  }
}
"@

if ($TitleMatch -eq "") { Write-Output "ERRO: informe o titulo da janela"; exit 1 }
$h = [Win]::FindByTitle($TitleMatch)
if ($h -eq [IntPtr]::Zero) { Write-Output "ERRO: nenhuma janela com titulo contendo '$TitleMatch'"; exit 1 }
if ([Win]::IsIconic($h)) { [void][Win]::ShowWindow($h, 9); Start-Sleep -Milliseconds 200 }
$r = New-Object Win+RECT; [void][Win]::GetWindowRect($h, [ref]$r)
$w = $r.Right - $r.Left; $ht = $r.Bottom - $r.Top
if ($w -le 0 -or $ht -le 0) { Write-Output "ERRO: dimensoes invalidas"; exit 1 }
$bmp = New-Object System.Drawing.Bitmap $w, $ht
$g = [System.Drawing.Graphics]::FromImage($bmp)
$hdc = $g.GetHdc()
[void][Win]::PrintWindow($h, $hdc, 2)   # PW_RENDERFULLCONTENT (pega conteudo mesmo fora da tela)
$g.ReleaseHdc($hdc); $g.Dispose()
$cw = $bmp.Width; $ch = $bmp.Height
$bmp.Save($OutPath, [System.Drawing.Imaging.ImageFormat]::Png)   # janela inteira, sem recorte
$bmp.Dispose()
if ($CloseAfter -ne 0) { [void][Win]::PostMessage($h, 0x0010, [IntPtr]::Zero, [IntPtr]::Zero) }  # WM_CLOSE
Write-Output "OK ${cw}x${ch} -> $OutPath"
