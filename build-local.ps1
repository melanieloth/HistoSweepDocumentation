#requires -Version 7
$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    # Prefer the MkDocs builder used by the GitHub Pages workflow whenever it is installed.
    python -c "import importlib.util, sys; sys.exit(importlib.util.find_spec('mkdocs') is None)"
    if ($LASTEXITCODE -eq 0) {
        python -m mkdocs build --strict
        if ($LASTEXITCODE -ne 0) { throw 'MkDocs build failed.' }
        return
    }

    $template = Get-Content -LiteralPath 'theme/main.html' -Raw -Encoding utf8
    $pages = Select-String -LiteralPath 'mkdocs.yml' -Pattern '^  - ([^:]+): ([\w-]+)\.md$'
    if (-not $pages) { throw 'No documentation pages were found in the MkDocs navigation.' }

    New-Item -ItemType Directory -Force -Path 'site' | Out-Null
    foreach ($page in $pages) {
        $title = $page.Matches[0].Groups[1].Value
        $slug = $page.Matches[0].Groups[2].Value
        $source = Get-Content -LiteralPath "docs/$slug.md" -Raw -Encoding utf8
        if (-not $source) { throw "No Markdown content in docs/$slug.md." }
        $body = (ConvertFrom-Markdown -InputObject $source).Html
        # The five pages sit at the same level. Preserve external source links and fragments.
        $body = $body -creplace 'href="(\./)?([\w-]+)\.md(?=[#?"])', 'href="$1$2.html'
        $encodedTitle = [Net.WebUtility]::HtmlEncode($title)
        $html = $template.Replace('{{ page.title|e }}', $encodedTitle).Replace('{{ page.content }}', $body)
        Set-Content -LiteralPath "site/$slug.html" -Value $html -NoNewline -Encoding utf8NoBOM
    }

    if (Test-Path -LiteralPath 'docs/assets') {
        New-Item -ItemType Directory -Force -Path 'site/assets' | Out-Null
        Get-ChildItem -LiteralPath 'docs/assets' -Force | Copy-Item -Destination 'site/assets' -Recurse -Force
    }
    python docs_hooks.py site
    if ($LASTEXITCODE -ne 0) { throw 'Could not build the documentation search index.' }
    Write-Output "Built $($pages.Count) pages in site/ using PowerShell Markdown."
}
finally {
    Pop-Location
}
