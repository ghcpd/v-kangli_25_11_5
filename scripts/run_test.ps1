param(
    [string]$ImagesDir = "images",
    [string]$Output = "outputs/detections.json",
    [double]$Threshold = 0.5
)

$script = Join-Path -Path $PSScriptRoot -ChildPath "detect.py"
python $script --images_dir $ImagesDir --output $Output --threshold $Threshold
