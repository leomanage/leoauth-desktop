```text
    __    __________  ___   __  __________  __
   / /   / ____/ __ \/   | / / / /_  __/ / / /
  / /   / __/ / / / / /| |/ / / / / / / /_/ / 
 / /___/ /___/ /_/ / ___ / /_/ / / / / __  /  
/_____/_____/\____/_/  |_\____/ /_/ /_/ /_/   
```
By LeoManage

**By LeoManage**

**Time-based authentication. Native desktop experience. Independent operation.**

LeoAuth Desktop is a Windows-based authentication application designed for managing authentication resources and generating time-based passwords through a graphical desktop interface.

Built on the [LeoAuth authentication library](https://github.com/leomanage/leoauth), the application supports both standard TOTP and custom LeoAuth authentication credentials, alongside Windows Hello integration and command-line management.

## Features

- Windows desktop interface built with PySide6.
- Standard TOTP and custom LeoAuth authentication support.
- Local authentication resource management.
- Windows Credential Manager integration.
- Windows Hello user verification.
- Configurable authentication timeout.
- Offline password generation.
- Command-line resource and application management.
- Dedicated Windows installer and uninstaller.
- Independent operation without requiring an external authentication service.

## Platform Support

LeoAuth Desktop is currently designed for 64-bit Microsoft Windows systems.

Windows Hello functionality requires Windows Hello to be configured for the current Windows user.

## Installation

Download the latest Windows installer from the official [GitHub Releases](https://github.com/leomanage/leoauth-desktop/releases) page.

Run `leoauth_installer.exe`, accept the End User License Agreement and follow the installation instructions.

Administrator privileges are required for installation and uninstallation.

The default installation directory is:

```text
C:\Program Files\LeoManage\LeoAuth\
```

## Command-Line Interface (CLI)

In addition to its graphical interface, LeoAuth Desktop provides command-line functionality for managing authentication resources and application settings.

|  Argument   |         Additional arguments          |              options              |                            Description                              |
|-------------|---------------------------------------|-----------------------------------|---------------------------------------------------------------------|
|  `--add`    |   `--issuer`, `--name`, `--secret`    |        Issuer, Name, Secret       | Adds a new authentication resource.                                 |
|             | `--digits`, `--algorithm`, `--period` | 6/8, SHA1/SHA256/SHA512, 15/30/60 | Additional, optional parameters to be used for totp type secret.    |
| `--remove`  |              `--title`                |        Resource Full Title        | Removes an existing authentication resource. Name based on `--list` |
| `--list`    |                 None                  |               None                | Lists configured authentication resources.                          |
| `--info`    |                 None                  |               None                | Displays application information.                                   |
| `--timeout` |              Timeout value            |             0(off)-60             | Configures the application timeout in minutes.                      |
| `--hello`   |           Configuration value         |              on/off               | Configures Windows Hello integration (requires timeout to be on).   |

Command-line operations return structured information indicating the operation's result.

For example, to list configured authentication resources using PowerShell:

```powershell
& "C:\Program Files\LeoManage\LeoAuth\leoauth.exe" --list
```

Authentication secrets supplied through command-line arguments may be exposed through terminal history, process inspection or system logging. Handle sensitive information accordingly.

## Building from Source

LeoAuth Desktop is developed using Python, PySide6 and C#/.NET. The application is compiled using Nuitka, with NSIS used to generate the Windows installer.

- [BUILD.md](BUILD.md) — Complete instructions for compiling the Windows Hello component, building LeoAuth Desktop and generating the Windows installer.
- [requirements.txt](requirements.txt) — Python dependencies required by the project.

Generated executables and intermediate build artifacts are excluded from the source code repository.

## Security

LeoAuth Desktop operates locally and does not require communication with an external authentication service for password generation.

Users are responsible for protecting their devices, authentication secrets and account recovery mechanisms. Accurate system time is required for time-based authentication.

Neither TOTP nor custom LeoAuth authentication inherently provides protection against real-time phishing or compromised endpoints.

Suspected security vulnerabilities should be reported privately to [hello@leomanage.com](mailto:hello@leomanage.com).

## Documentation

Official documentation is available at:

[https://docs.leomanage.com/leoauth](https://docs.leomanage.com/leoauth)

The underlying authentication library is maintained independently at:

[https://github.com/leomanage/leoauth](https://github.com/leomanage/leoauth)

## Licensing

LeoAuth Desktop is source-available software provided for personal, non-commercial use under the applicable licensing terms and End User License Agreement.

**Commercial and organizational use, including internal business use, is prohibited without prior express written authorization from LeoManage, subject to rights independently granted under applicable licenses.**

For commercial licensing inquiries, contact LeoManage through:

- Website: [https://leomanage.com](https://leomanage.com)
- Email: [hello@leomanage.com](mailto:hello@leomanage.com)

Contacting LeoManage does not constitute authorization. Commercial use requires written approval.

Third-party components remain subject to their respective licensing terms.

## Disclaimer

To the maximum extent permitted by applicable law, LeoAuth Desktop is provided "AS IS", without warranties of any kind.

LeoManage disclaims liability for damages arising from the use, misuse, failure or inability to use the application, including cybersecurity incidents, unauthorized access, credential compromise, data loss and financial or operational damages.

Use of the application is subject to the applicable license and End User License Agreement. Nothing in this disclaimer excludes liability that cannot lawfully be excluded.

## Developer

Developed and maintained by **LeoManage**.

Website: [https://leomanage.com](https://leomanage.com)

Copyright © 2026 LeoManage. All rights reserved regarding proprietary LeoAuth components.