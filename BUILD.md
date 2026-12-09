# LeoAuth Desktop — Build Instructions

This document provides instructions for compiling LeoAuth Desktop from source and generating a distributable Windows installer.

LeoAuth Desktop is developed and maintained by LeoManage.

## 1. Prerequisites

Before proceeding, ensure that the following software is installed and properly configured on your system:

- Microsoft Windows (64-bit).
- Python.
- Microsoft .NET SDK.
- Nullsoft Scriptable Install System (NSIS).
- A compatible C/C++ compiler supported by Nuitka.

Official download resources:

- Python: https://www.python.org/downloads/
- .NET SDK: https://dotnet.microsoft.com/en-us/download/dotnet/11.0
- NSIS: https://nsis.sourceforge.io/Download
- Nuitka: https://nuitka.net/

All commands provided in this document are intended to be executed using Windows PowerShell unless otherwise specified.

## 2. Building the Windows Hello Component

The Windows Hello component (`hello_there.exe`) is a separate application responsible for requesting Windows Hello authentication on behalf of LeoAuth Desktop.

This component must be compiled before building the main LeoAuth application.

### 2.1. Verify the .NET SDK installation

Ensure that the required .NET SDK is installed by executing:

```powershell
dotnet --version
```

### 2.2. Navigate to the project directory

From the root directory of the repository, execute:

```powershell
cd _Hello\hello_there
```

### 2.3. Compile and publish the application

Execute the following command:

```powershell
dotnet publish -c Release -r win-x64 --self-contained true -p:PublishSingleFile=true -p:IncludeNativeLibrariesForSelfExtract=true -o ./published
```

This command generates a self-contained, single-file executable targeting 64-bit Windows systems.

### 2.4. Copy the compiled executable

Return to the root directory of the repository:

```powershell
cd ..\..
```

Copy the generated executable to the location expected by LeoAuth Desktop:

```powershell
Copy-Item "_Hello\hello_there\published\hello_there.exe" "_Hello\hello_there.exe" -Force
```

Verify that the following file exists before proceeding:

```text
_Hello\hello_there.exe
```

## 3. Building LeoAuth Desktop

LeoAuth Desktop is compiled using Nuitka to produce a standalone Windows executable.

All commands in this section must be executed from the root directory of the repository.

### 3.1. Create a Python virtual environment

Creating a dedicated virtual environment is strongly recommended to isolate project dependencies from other Python installations.

```powershell
python -m venv .venv
```

### 3.2. Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3.3. Install project dependencies

```powershell
python -m pip install -r requirements.txt
```

If Nuitka is not included in the project's dependencies, install it separately:

```powershell
python -m pip install nuitka
```

### 3.4. Compile LeoAuth Desktop

Execute the following command:

```powershell
python -m nuitka --standalone --onefile --enable-plugin=pyside6 --include-package=_Functions --include-package=leoauth --include-package=keyring --include-data-files=_Hello/hello_there.exe=_Hello/hello_there.exe --include-data-dir=_Assets=_Assets --windows-icon-from-ico=_Assets/Icon.ico --windows-console-mode=attach --output-filename=leoauth.exe --output-dir=build --assume-yes-for-downloads main.py
```

During the compilation process, Nuitka may download additional compilation tools and dependencies.

Depending on the system's hardware and configuration, compilation may take several minutes.

Upon successful compilation, the executable will be available at:

```text
build\leoauth.exe
```

### 3.5. Verify the compiled application

Before generating the installer, launch the compiled executable and verify that the application operates as expected.

```powershell
.\build\leoauth.exe
```

Ensure that the application interface, graphical assets, Windows Hello integration, and authentication functionality operate correctly.

## 4. Version Management

LeoAuth Desktop follows the Major, Minor, and Patch versioning convention:

```text
MAJOR.MINOR.PATCH
```

For example:

```text
1.0.0
1.1.0
1.1.1
2.0.0
```

Version components are defined as follows:

- **Major:** Significant changes, including incompatible or breaking changes.
- **Minor:** New functionality and backward-compatible improvements.
- **Patch:** Bug fixes, security fixes, and minor corrections.

When preparing a new release, ensure that the application version is updated consistently across the following files.

### main.py

```python
self.APP_VERSION = '1.0.0'
```

### installer/install.bat

```bat
set "APP_VERSION=1.0.0"
```

### installer/installer.nsi

```nsis
!define APP_VERSION "1.0.0"
```

All version declarations must match before compiling the application and generating the installer.

## 5. Building the Windows Installer

LeoAuth Desktop uses the Nullsoft Scriptable Install System (NSIS) to generate its Windows installer.

The main LeoAuth executable must be successfully compiled before proceeding.

### 5.1. Verify the required files

Ensure that the following files are available:

```text
build/
└── leoauth.exe

installer/
├── EULA.txt
├── install.bat
├── installer.nsi
└── uninstall.bat

_Assets/
└── Icon.ico
```

The End User License Agreement, installation scripts, and graphical assets are required during installer compilation.

### 5.2. Compile the installer

The installer may be compiled using either the NSIS graphical interface or the command-line interface.

#### Option A — Graphical interface

1. Open NSIS.
2. Select **Compile NSI scripts**.
3. Open the following script:

   ```text
   installer\installer.nsi
   ```

4. Wait for the compilation process to complete.

#### Option B — Command-line interface

From the root directory of the repository, execute:

```powershell
makensis installer\installer.nsi
```

If NSIS is not available through the system PATH, execute:

```powershell
& "C:\Program Files (x86)\NSIS\makensis.exe" "installer\installer.nsi"
```

### 5.3. Locate the generated installer

Upon successful compilation, the Windows installer will be available at:

```text
build\leoauth_installer.exe
```

## 6. Release Verification

Before distributing a newly compiled version of LeoAuth Desktop, verify the following:

- Application and installer version numbers are consistent.
- The compiled application launches successfully.
- Windows Hello authentication operates correctly.
- Application icons and graphical assets are displayed correctly.
- The installer requests administrator privileges.
- The End User License Agreement is displayed correctly and requires acceptance.
- The installation script executes successfully.
- Application shortcuts are created correctly.
- LeoAuth Desktop appears in Windows Installed Apps.
- The uninstaller executes successfully.
- The uninstallation script performs the intended cleanup.
- Installation and uninstallation are tested on a clean Windows environment.

Testing in a dedicated virtual machine is strongly recommended before publishing a public release.

## 7. Distribution

Compiled executables, installers, intermediate compilation files, and other generated build artifacts are intentionally excluded from the source code repository.

Public releases should be distributed through the official LeoAuth Desktop GitHub Releases page.

Do not commit generated build artifacts or machine-specific configuration files to the repository.

## 8. Documentation and Support

Official documentation:

https://docs.leomanage.com/leoauth

LeoAuth project:

https://github.com/leomanage/leoauth

LeoAuth Desktop project:

https://github.com/leomanage/leoauth-desktop

Leo