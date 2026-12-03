# MiniOS.beta

This repository gives you a preview of upcoming flagship releases, including **MiniOS 4 — Everglades**.

## Download and run Everglades (Windows)

### 1. Download the complete preview

[**Download MiniOS.beta as a ZIP**](https://github.com/akakww147-design/MiniOS.beta/archive/refs/heads/main.zip)

The ZIP contains `everglades.py` and the repository files needed for this preview. The app uses Python's built-in Tkinter library; no extra Python packages are needed.

### 2. Install Python if needed

If Python is not installed, download Python 3 from [python.org](https://www.python.org/downloads/windows/). During setup, enable **Add python.exe to PATH**.

### 3. Extract the ZIP

In Downloads, right-click the ZIP and choose **Extract All**. Open the extracted `MiniOS.beta-main` folder.

### 4. Open PowerShell in the extracted folder

Open the folder in File Explorer, click its address bar, type `powershell`, and press **Enter**. This opens PowerShell in the correct folder.

### 5. Run Everglades

Type this first command and press **Enter**:

```powershell
py .\everglades.py
```

If `py` is not recognized, try:

```powershell
python .\everglades.py
```

## Preview features

- Everglades-inspired desktop wallpaper and selectable themes
- Start menu, dock, and live clock
- Terminal with simulated commands (`help` lists them)
- Virtual Files app with create, edit, and delete for virtual files
- Notes editor, Calculator, and Settings

This is a desktop preview, not a full operating system. Files created in the virtual filesystem are held in memory and reset when the app closes. The terminal does not run Windows shell commands, and its shutdown command does not power off your PC.
