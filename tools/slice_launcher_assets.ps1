param(
    [string]$Source = (Join-Path $PSScriptRoot "..\..\laucher.png"),
    [string]$Output = (Join-Path $PSScriptRoot "..\assets\ui")
)

Add-Type -AssemblyName System.Drawing

$assets = @(
    @{ Category = "branding"; Name = "rookgaard-logo"; X = 48; Y = 736; W = 252; H = 128 },
    @{ Category = "menu"; Name = "home-active"; X = 329; Y = 746; W = 55; H = 77 },
    @{ Category = "menu"; Name = "news"; X = 397; Y = 757; W = 43; H = 53 },
    @{ Category = "menu"; Name = "account"; X = 455; Y = 756; W = 43; H = 54 },
    @{ Category = "menu"; Name = "settings"; X = 515; Y = 756; W = 45; H = 54 },
    @{ Category = "menu"; Name = "support"; X = 577; Y = 756; W = 47; H = 54 },
    @{ Category = "buttons"; Name = "play"; X = 665; Y = 741; W = 151; H = 47 },
    @{ Category = "buttons"; Name = "view-all"; X = 665; Y = 788; W = 151; H = 38 },
    @{ Category = "buttons"; Name = "cancel"; X = 665; Y = 826; W = 151; H = 38 },
    @{ Category = "buttons"; Name = "arrow-red"; X = 827; Y = 742; W = 35; H = 39 },
    @{ Category = "buttons"; Name = "arrow-muted"; X = 827; Y = 785; W = 35; H = 38 },
    @{ Category = "components"; Name = "ornamental-divider"; X = 894; Y = 745; W = 365; H = 28 },
    @{ Category = "components"; Name = "panel-empty"; X = 894; Y = 776; W = 88; H = 90 },
    @{ Category = "components"; Name = "panel-red-header"; X = 990; Y = 776; W = 101; H = 90 },
    @{ Category = "components"; Name = "server-status"; X = 1097; Y = 782; W = 161; H = 79 },
    @{ Category = "components"; Name = "progress-bar"; X = 894; Y = 870; W = 365; H = 37 },
    @{ Category = "social"; Name = "discord"; X = 1292; Y = 742; W = 57; H = 57 },
    @{ Category = "social"; Name = "facebook"; X = 1353; Y = 742; W = 57; H = 57 },
    @{ Category = "social"; Name = "website"; X = 1414; Y = 742; W = 57; H = 57 },
    @{ Category = "characters"; Name = "knight-example"; X = 1305; Y = 850; W = 108; H = 132 },
    @{ Category = "backgrounds"; Name = "rookgaard-village-banner"; X = 44; Y = 908; W = 558; H = 100 },
    @{ Category = "decorations"; Name = "rookgaard-banner"; X = 638; Y = 910; W = 52; H = 91 },
    @{ Category = "decorations"; Name = "wooden-sign"; X = 694; Y = 910; W = 66; H = 91 },
    @{ Category = "decorations"; Name = "crossed-swords-shield"; X = 764; Y = 906; W = 83; H = 96 },
    @{ Category = "decorations"; Name = "stone-well"; X = 853; Y = 910; W = 96; H = 92 },
    @{ Category = "decorations"; Name = "pine-tree"; X = 956; Y = 906; W = 79; H = 96 },
    @{ Category = "decorations"; Name = "mossy-rock"; X = 1039; Y = 914; W = 92; H = 88 }
)

function Save-Crop {
    param($Image, $Asset, [string]$Root)

    $directory = Join-Path $Root $Asset.Category
    New-Item -ItemType Directory -Force -Path $directory | Out-Null
    $path = Join-Path $directory ($Asset.Name + ".png")
    $rect = New-Object System.Drawing.Rectangle($Asset.X, $Asset.Y, $Asset.W, $Asset.H)
    $crop = New-Object System.Drawing.Bitmap($Asset.W, $Asset.H, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $graphics = [System.Drawing.Graphics]::FromImage($crop)
    $graphics.DrawImage($Image, (New-Object System.Drawing.Rectangle(0, 0, $Asset.W, $Asset.H)), $rect, [System.Drawing.GraphicsUnit]::Pixel)
    $graphics.Dispose()
    $crop.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
    $crop.Dispose()
    return $path
}

$sourcePath = (Resolve-Path $Source).Path
New-Item -ItemType Directory -Force -Path $Output | Out-Null
$image = [System.Drawing.Bitmap]::FromFile($sourcePath)

$manifest = foreach ($asset in $assets) {
    $savedPath = Save-Crop -Image $image -Asset $asset -Root $Output
    [PSCustomObject]@{
        name = $asset.Name
        category = $asset.Category
        file = ($asset.Category + "/" + $asset.Name + ".png")
        width = $asset.W
        height = $asset.H
        source_rect = @($asset.X, $asset.Y, $asset.W, $asset.H)
    }
}

$image.Dispose()
$manifest | ConvertTo-Json -Depth 4 | Set-Content -Encoding UTF8 (Join-Path $Output "manifest.json")

$readme = @"
# Launcher UI assets

Recortes extraidos de `laucher.png`. O arquivo original foi preservado.

- `backgrounds`: banner panoramico do vilarejo
- `branding`: logo principal
- `buttons`: botoes e setas
- `characters`: personagem de exemplo
- `components`: paineis, divisor, status e barra de progresso
- `decorations`: elementos medievais decorativos
- `menu`: icones da navegacao lateral
- `social`: Discord, Facebook e website

As coordenadas e dimensoes originais estao em `manifest.json`.
"@
$readme | Set-Content -Encoding UTF8 (Join-Path $Output "README.md")

Write-Output ("Extracted {0} assets to {1}" -f $assets.Count, (Resolve-Path $Output).Path)
