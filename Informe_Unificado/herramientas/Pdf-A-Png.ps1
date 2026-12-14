param([string]$Pdf,[string]$Prefix,[int]$W=1600)
# Rasteriza cada página de un PDF a "$Prefix_<n>.png" (ancho $W), para las láminas del informe.
Add-Type -AssemblyName System.Runtime.WindowsRuntime; Add-Type -AssemblyName System.Drawing
$null=[Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]; $null=[Windows.Data.Pdf.PdfDocument,Windows.Data.Pdf,ContentType=WindowsRuntime]; $null=[Windows.Storage.Streams.InMemoryRandomAccessStream,Windows.Storage.Streams,ContentType=WindowsRuntime]
$m=[System.WindowsRuntimeSystemExtensions].GetMethods()
$at=($m|?{$_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'})[0]
$aa=($m|?{$_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncAction'})[0]
function Wait-Op($o,$t){$k=$at.MakeGenericMethod($t).Invoke($null,@($o));$k.Wait();$k.Result}
$f=Wait-Op ([Windows.Storage.StorageFile]::GetFileFromPathAsync((Get-Item $Pdf).FullName)) ([Windows.Storage.StorageFile])
$d=Wait-Op ([Windows.Data.Pdf.PdfDocument]::LoadFromFileAsync($f)) ([Windows.Data.Pdf.PdfDocument])
for($i=0;$i -lt $d.PageCount;$i++){
  $pg=$d.GetPage($i);$s=New-Object Windows.Storage.Streams.InMemoryRandomAccessStream;$o=New-Object Windows.Data.Pdf.PdfPageRenderOptions;$o.DestinationWidth=$W
  $aa.Invoke($null,@($pg.RenderToStreamAsync($s,$o))).Wait()
  $b=New-Object System.Drawing.Bitmap ([System.IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($s))
  $out="$($Prefix)_$($i+1).png"; $b.Save($out,[System.Drawing.Imaging.ImageFormat]::Png); $b.Dispose(); $out
}
