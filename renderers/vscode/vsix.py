"""Serialize VS Code resources and build a reproducible extension archive."""

import io
import json
from pathlib import Path
import zipfile

from generator import PROJECT_ROOT

VERSION = "0.1.18"


def json_bytes(data: object) -> bytes:
    return (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode()


def package(
    theme: bytes, stylesheet: bytes, settings: bytes, extension_dir: Path
) -> bytes:
    """Package the theme and local background manager reproducibly."""
    manifest = {
        "name": "iris-nocturne",
        "displayName": "Iris Nocturne",
        "description": "A blue-violet dark theme inspired by Neon Noir.",
        "version": VERSION,
        "publisher": "protagonist",
        "license": "MIT",
        "engines": {"vscode": "^1.90.0"},
        "categories": ["Themes"],
        "icon": "images/icon.png",
        "main": "./background/extension.js",
        "extensionKind": ["ui"],
        "activationEvents": ["onStartupFinished"],
        "contributes": {
            "commands": [
                {"command": "irisNocturne." + command,
                 "title": "Iris Nocturne: " + title}
                for command, title in (
                    ("enableGradient", "Enable Gradient"),
                    ("disableGradient", "Disable Gradient"),
                    ("restoreAppearance", "Restore Previous Appearance"),
                    ("reapplyBackground", "Reapply Background"),
                )
            ],
            "configuration": {
                "title": "Iris Nocturne",
                "properties": {
                    "irisNocturne.customCssImports": {
                        "type": "array", "items": {"type": "string"},
                        "default": [], "scope": "machine",
                        "description": "CSS URLs migrated from the legacy loader. Run Reapply Background after changes.",
                    },
                },
            },
            "themes": [
                {
                    "label": "Iris Nocturne",
                    "uiTheme": "vs-dark",
                    "path": "./themes/iris-nocturne-color-theme.json",
                }
            ]
        },
    }
    vsix_manifest = f'''<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
  <Metadata>
    <Identity Language="en-US" Id="iris-nocturne" Version="{VERSION}" Publisher="protagonist"/>
    <DisplayName>Iris Nocturne</DisplayName>
    <Description xml:space="preserve">A blue-violet dark theme inspired by Neon Noir.</Description>
    <Tags>theme,dark</Tags><Categories>Themes</Categories>
    <Properties><Property Id="Microsoft.VisualStudio.Code.Engine" Value="^1.90.0"/></Properties>
    <License>extension/LICENSE</License>
    <Icon>extension/images/icon.png</Icon>
  </Metadata>
  <Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation>
  <Dependencies/>
  <Assets>
    <Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/>
    <Asset Type="Microsoft.VisualStudio.Services.Content.Details" Path="extension/README.md" Addressable="true"/>
    <Asset Type="Microsoft.VisualStudio.Services.Content.License" Path="extension/LICENSE" Addressable="true"/>
    <Asset Type="Microsoft.VisualStudio.Services.Icons.Default" Path="extension/images/icon.png" Addressable="true"/>
  </Assets>
</PackageManifest>
'''
    content_types = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="json" ContentType="application/json"/>
  <Default Extension="css" ContentType="text/css"/>
  <Default Extension="js" ContentType="application/javascript"/>
  <Default Extension="png" ContentType="image/png"/>
  <Default Extension="md" ContentType="text/markdown"/>
  <Default Extension="vsixmanifest" ContentType="text/xml"/>
  <Default Extension="" ContentType="text/plain"/>
</Types>
"""
    files = {
        "[Content_Types].xml": content_types.encode(),
        "extension.vsixmanifest": vsix_manifest.encode(),
        "extension/package.json": json_bytes(manifest),
        "extension/themes/iris-nocturne-color-theme.json": theme,
        "extension/background/iris-nocturne.css": stylesheet,
        **{
            "extension/background/" + name: (extension_dir / name).read_bytes()
            for name in (
                "extension.js", "background.js", "settings-text.js",
                "managed-appearance.json",
            )
        },
        "extension/background/settings.example.json": settings,
        "extension/images/icon.png": (extension_dir / "icon.png").read_bytes(),
        "extension/README.md": (PROJECT_ROOT / "ports/vscode/README.md").read_bytes(),
        "extension/LICENSE": (PROJECT_ROOT / "LICENSE").read_bytes(),
    }
    buffer = io.BytesIO()
    with zipfile.ZipFile(
        buffer, "w", compression=zipfile.ZIP_DEFLATED
    ) as archive:
        for name, data in files.items():
            entry = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data)
    return buffer.getvalue()
