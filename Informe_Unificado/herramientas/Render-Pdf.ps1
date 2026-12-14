param([string]$Pdf,[string]$Out,[string]$Pages,[int]$W=640,[int]$Cols=3,[int]$Per=6)
Add-Type -AssemblyName System.Runtime.WindowsRuntime; Add-Type -AssemblyName System.Drawing
$null=[Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]; $null=[Windows.Data.Pdf.PdfDocument,Windows.Data.Pdf,ContentType=WindowsRuntime]; $null=[Windows.Storage.Streams.InMemoryRandomAccessStream,Windows.Storage.Streams,ContentType=WindowsRuntime]
$m=[System.WindowsRuntimeSystemExtensions].GetMethods()
$at=($m|?{$_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'})[0]
$aa=($m|?{$_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncAction'})[0]
function Wait-Op($o,$t){$k=$at.MakeGenericMethod($t).Invoke($null,@($o));$k.Wait();$k.Result}
$p=Get-Item $Pdf | select -First 1
$f=Wait-Op ([Windows.Storage.StorageFile]::GetFileFromPathAsync($p.FullName)) ([Windows.Storage.StorageFile])
$d=Wait-Op ([Windows.Data.Pdf.PdfDocument]::LoadFromFileAsync($f)) ([Windows.Data.Pdf.PdfDocument])
$list=@(); foreach($t in $Pages.Split(',')){ if($t -match '^(\d+)-(\d+)$'){$list+=([int]$matches[1])..([Math]::Min([int]$matches[2],$d.PageCount))}elseif($t -eq 'all'){$list+=1..$d.PageCount}else{$list+=[int]$t} }
$imgs=@(); foreach($i in $list){ $pg=$d.GetPage($i-1);$s=New-Object Windows.Storage.Streams.InMemoryRandomAccessStream;$o=New-Object Windows.Data.Pdf.PdfPageRenderOptions;$o.DestinationWidth=$W
 $aa.Invoke($null,@($pg.RenderToStreamAsync($s,$o))).Wait(); $imgs+=New-Object System.Drawing.Bitmap ([System.IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($s)) }
$n=0
for($j=0;$j -lt $imgs.Count;$j+=$Per){ $c=[Math]::Min($Per,$imgs.Count-$j);$h=($imgs|%{$_.Height}|measure -Maximum).Maximum;$rows=[int][Math]::Ceiling($c/$Cols)
 $b=New-Object System.Drawing.Bitmap ($W*$Cols),($h*$rows);$g=[System.Drawing.Graphics]::FromImage($b);$g.Clear('White')
 for($q=0;$q -lt $c;$q++){$im=$imgs[$j+$q];$g.DrawImage($im,[int]($W*($q%$Cols)),[int]($h*[Math]::Floor($q/$Cols)),$W,$im.Height);$g.DrawString("p$($list[$j+$q])",(New-Object System.Drawing.Font 'Arial',13),[System.Drawing.Brushes]::Red,[single]($W*($q%$Cols)+4),[single]($h*[Math]::Floor($q/$Cols)+4))}
 $b.Save("$Out-$n.png");"$Out-$n.png";$n++;$g.Dispose();$b.Dispose() }
"paginas: $($d.PageCount)"
