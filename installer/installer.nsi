; ============================================================
; LeoAuth Desktop Installer
; Developed and maintained by LeoManage.
; Copyright (C) 2026 LeoManage.
; ============================================================

Unicode True

; ------------------------------------------------------------
; Libraries
; ------------------------------------------------------------

!include "MUI2.nsh"
!include "LogicLib.nsh"
!include "x64.nsh"

; ------------------------------------------------------------
; Application information
; ------------------------------------------------------------

!define APP_NAME "LeoAuth"
!define APP_VERSION "1.0.1"
!define APP_PUBLISHER "LeoManage"
!define APP_WEBSITE "https://leomanage.com"
!define APP_DOCUMENTATION "https://docs.leomanage.com/leoauth"
!define APP_EXECUTABLE "leoauth.exe"

!define APP_REGISTRY "Software\LeoManage\LeoAuth"
!define UNINSTALL_REGISTRY "Software\Microsoft\Windows\CurrentVersion\Uninstall\LeoAuth"

; ------------------------------------------------------------
; Installer configuration
; ------------------------------------------------------------

Name "${APP_NAME} Desktop"
Caption "${APP_NAME} Desktop Setup"
OutFile "..\build\leoauth_installer.exe"

InstallDir "$PROGRAMFILES64\LeoManage\LeoAuth"
InstallDirRegKey HKLM "${APP_REGISTRY}" "InstallDir"

RequestExecutionLevel admin

SetCompressor /SOLID lzma

ShowInstDetails show
ShowUninstDetails show

BrandingText "LeoManage | LeoAuth Desktop"

; ------------------------------------------------------------
; Executable metadata
; ------------------------------------------------------------

VIProductVersion "${APP_VERSION}.0"

VIAddVersionKey "ProductName" "${APP_NAME} Desktop"
VIAddVersionKey "CompanyName" "${APP_PUBLISHER}"
VIAddVersionKey "FileDescription" "${APP_NAME} Desktop Installer"
VIAddVersionKey "FileVersion" "${APP_VERSION}"
VIAddVersionKey "ProductVersion" "${APP_VERSION}"
VIAddVersionKey "LegalCopyright" "Copyright (C) 2026 LeoManage. All rights reserved."

; ------------------------------------------------------------
; Installer and uninstaller branding
; ------------------------------------------------------------

!define MUI_ICON "..\_Assets\Icon.ico"
!define MUI_UNICON "..\_Assets\Icon.ico"

!define MUI_ABORTWARNING
!define MUI_UNABORTWARNING

; ------------------------------------------------------------
; Welcome page
; ------------------------------------------------------------

!define MUI_WELCOMEPAGE_TITLE "Welcome to LeoAuth Desktop Setup"

!define MUI_WELCOMEPAGE_TEXT "This wizard will guide you through the installation of LeoAuth Desktop.$\r$\n$\r$\nLeoAuth is developed and maintained by LeoManage.$\r$\n$\r$\nIt is recommended that you close any running instances of LeoAuth before continuing.$\r$\n$\r$\nClick Next to continue."

!insertmacro MUI_PAGE_WELCOME

; ------------------------------------------------------------
; License agreement
; ------------------------------------------------------------

!define MUI_LICENSEPAGE_CHECKBOX

!define MUI_LICENSEPAGE_CHECKBOX_TEXT "I have read and accept the End User License Agreement."

!insertmacro MUI_PAGE_LICENSE "EULA.txt"

; ------------------------------------------------------------
; Installation directory
; ------------------------------------------------------------

!insertmacro MUI_PAGE_DIRECTORY

; ------------------------------------------------------------
; Installation progress
; ------------------------------------------------------------

!insertmacro MUI_PAGE_INSTFILES

; ------------------------------------------------------------
; Installation completion
; ------------------------------------------------------------

!define MUI_FINISHPAGE_TITLE "LeoAuth Desktop Setup Complete"

!define MUI_FINISHPAGE_TEXT "LeoAuth Desktop has been successfully installed on your computer.$\r$\n$\r$\nYou can launch LeoAuth from the Windows Start Menu or your desktop.$\r$\n$\r$\nThank you for choosing LeoManage."

!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_TEXT "Visit the LeoManage website"
!define MUI_FINISHPAGE_RUN_FUNCTION OpenLeoManageWebsite

!define MUI_FINISHPAGE_LINK "LeoAuth Documentation"
!define MUI_FINISHPAGE_LINK_LOCATION "${APP_DOCUMENTATION}"

!insertmacro MUI_PAGE_FINISH

; ------------------------------------------------------------
; Uninstaller pages
; ------------------------------------------------------------

!define MUI_UNWELCOMEPAGE_TITLE "Uninstall LeoAuth Desktop"

!define MUI_UNWELCOMEPAGE_TEXT "This wizard will remove LeoAuth Desktop from your computer.$\r$\n$\r$\nPlease close LeoAuth before continuing."

!insertmacro MUI_UNPAGE_WELCOME
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES

!define MUI_FINISHPAGE_TITLE "LeoAuth Desktop Uninstalled"

!define MUI_FINISHPAGE_TEXT "LeoAuth Desktop has been removed from your computer.$\r$\n$\r$\nThank you for using LeoManage software."

!insertmacro MUI_UNPAGE_FINISH

; ------------------------------------------------------------
; Languages
; ------------------------------------------------------------

!insertmacro MUI_LANGUAGE "English"

; ------------------------------------------------------------
; Initialization
; ------------------------------------------------------------

Function .onInit

    SetShellVarContext all

    ${If} ${RunningX64}
        SetRegView 64
    ${Else}
        MessageBox MB_OK|MB_ICONSTOP \
            "This version of LeoAuth requires a 64-bit Windows operating system."
        Abort
    ${EndIf}

FunctionEnd

Function un.onInit

    SetShellVarContext all
    SetRegView 64

FunctionEnd

; ------------------------------------------------------------
; Website function
; ------------------------------------------------------------

Function OpenLeoManageWebsite

    ExecShell "open" "${APP_WEBSITE}"

FunctionEnd

; ============================================================
; Installation
; ============================================================

Section "LeoAuth Desktop" SEC_MAIN

    SectionIn RO

    SetShellVarContext all

    ; --------------------------------------------------------
    ; Create installation directory
    ; --------------------------------------------------------

    SetOutPath "$INSTDIR"

    ; --------------------------------------------------------
    ; Install application files
    ; --------------------------------------------------------

    DetailPrint "Installing LeoAuth Desktop..."

    File "..\build\leoauth.exe"
    File "install.bat"
    File "uninstall.bat"
    File "EULA.txt"

    ; --------------------------------------------------------
    ; Execute installation script
    ; --------------------------------------------------------

    DetailPrint "Configuring LeoAuth Desktop..."

    ClearErrors

    ExecWait '"$SYSDIR\cmd.exe" /D /C ""$INSTDIR\install.bat""' $0

    ${If} ${Errors}
        MessageBox MB_OK|MB_ICONSTOP \
            "The LeoAuth installation script could not be executed."
        Abort
    ${EndIf}

    ${If} $0 != 0
        MessageBox MB_OK|MB_ICONSTOP \
            "LeoAuth configuration failed. Error code: $0"
        Abort
    ${EndIf}

    ; --------------------------------------------------------
    ; Create uninstaller
    ; --------------------------------------------------------

    DetailPrint "Creating uninstaller..."

    WriteUninstaller "$INSTDIR\uninstall.exe"

    ; --------------------------------------------------------
    ; Create Start Menu shortcuts
    ; --------------------------------------------------------

    DetailPrint "Creating Start Menu shortcuts..."

    CreateDirectory "$SMPROGRAMS\LeoManage\LeoAuth"

    CreateShortCut \
        "$SMPROGRAMS\LeoManage\LeoAuth\LeoAuth.lnk" \
        "$INSTDIR\${APP_EXECUTABLE}"

    CreateShortCut \
        "$SMPROGRAMS\LeoManage\LeoAuth\Uninstall LeoAuth.lnk" \
        "$INSTDIR\uninstall.exe"

    ; --------------------------------------------------------
    ; Create desktop shortcut
    ; --------------------------------------------------------

    CreateShortCut \
        "$DESKTOP\LeoAuth.lnk" \
        "$INSTDIR\${APP_EXECUTABLE}"

    ; --------------------------------------------------------
    ; Register application
    ; --------------------------------------------------------

    DetailPrint "Registering LeoAuth Desktop with Windows..."

    WriteRegStr HKLM "${APP_REGISTRY}" \
        "InstallDir" "$INSTDIR"

    WriteRegStr HKLM "${APP_REGISTRY}" \
        "Version" "${APP_VERSION}"

    ; --------------------------------------------------------
    ; Windows Installed Apps registration
    ; --------------------------------------------------------

    WriteRegStr HKLM "${UNINSTALL_REGISTRY}" \
        "DisplayName" "${APP_NAME} Desktop"

    WriteRegStr HKLM "${UNINSTALL_REGISTRY}" \
        "DisplayVersion" "${APP_VERSION}"

    WriteRegStr HKLM "${UNINSTALL_REGISTRY}" \
        "Publisher" "${APP_PUBLISHER}"

    WriteRegStr HKLM "${UNINSTALL_REGISTRY}" \
        "InstallLocation" "$INSTDIR"

    WriteRegStr HKLM "${UNINSTALL_REGISTRY}" \
        "DisplayIcon" "$INSTDIR\${APP_EXECUTABLE},0"

    WriteRegStr HKLM "${UNINSTALL_REGISTRY}" \
        "UninstallString" '"$INSTDIR\uninstall.exe"'

    WriteRegStr HKLM "${UNINSTALL_REGISTRY}" \
        "QuietUninstallString" '"$INSTDIR\uninstall.exe" /S'

    WriteRegStr HKLM "${UNINSTALL_REGISTRY}" \
        "URLInfoAbout" "${APP_WEBSITE}"

    WriteRegStr HKLM "${UNINSTALL_REGISTRY}" \
        "HelpLink" "${APP_DOCUMENTATION}"

    WriteRegDWORD HKLM "${UNINSTALL_REGISTRY}" \
        "NoModify" 1

    WriteRegDWORD HKLM "${UNINSTALL_REGISTRY}" \
        "NoRepair" 1

    DetailPrint "LeoAuth Desktop installation completed."

SectionEnd

; ============================================================
; Uninstallation
; ============================================================

Section "Uninstall"

    SetShellVarContext all

    SetOutPath "$INSTDIR"

    ; --------------------------------------------------------
    ; Execute uninstallation script
    ; --------------------------------------------------------

    DetailPrint "Removing LeoAuth Desktop configuration..."

    ClearErrors

    ExecWait '"$SYSDIR\cmd.exe" /D /C ""$INSTDIR\uninstall.bat""' $0

    ${If} ${Errors}
        MessageBox MB_OK|MB_ICONSTOP \
            "The LeoAuth uninstallation script could not be executed."
        Abort
    ${EndIf}

    ${If} $0 != 0
        MessageBox MB_OK|MB_ICONSTOP \
            "LeoAuth configuration removal failed. Error code: $0"
        Abort
    ${EndIf}

    ; --------------------------------------------------------
    ; Remove shortcuts
    ; --------------------------------------------------------

    DetailPrint "Removing shortcuts..."

    Delete "$DESKTOP\LeoAuth.lnk"

    Delete "$SMPROGRAMS\LeoManage\LeoAuth\LeoAuth.lnk"
    Delete "$SMPROGRAMS\LeoManage\LeoAuth\Uninstall LeoAuth.lnk"

    RMDir "$SMPROGRAMS\LeoManage\LeoAuth"
    RMDir "$SMPROGRAMS\LeoManage"

    ; --------------------------------------------------------
    ; Remove application files
    ; --------------------------------------------------------

    DetailPrint "Removing application files..."

    Delete /REBOOTOK "$INSTDIR\${APP_EXECUTABLE}"
    Delete "$INSTDIR\install.bat"
    Delete "$INSTDIR\uninstall.bat"
    Delete "$INSTDIR\EULA.txt"
    Delete /REBOOTOK "$INSTDIR\uninstall.exe"

    SetOutPath "$TEMP"

    RMDir /REBOOTOK "$INSTDIR"

    ; --------------------------------------------------------
    ; Remove Windows registration
    ; --------------------------------------------------------

    DetailPrint "Removing Windows application registration..."

    DeleteRegKey HKLM "${UNINSTALL_REGISTRY}"
    DeleteRegKey HKLM "${APP_REGISTRY}"

    DetailPrint "LeoAuth Desktop uninstallation completed."

SectionEnd