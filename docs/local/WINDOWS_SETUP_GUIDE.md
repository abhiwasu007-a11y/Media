# Windows setup guide (AMW Media Factory, local)

Needs Windows 10/11 with `winget` (App Installer), about 5 GB free for the app (+2 GB for the optional depth
model) and space for videos on the data drive.

1. **Get the code** (once). Open *PowerShell* and paste:
   ```
   winget install -e --id Git.Git
   ```
   Close PowerShell, open it again, then:
   ```
   cd $HOME; git clone -b ccr-b1e90a39-0g1b1l https://github.com/abhiwasu007-a11y/Media.git AMW-Media
   ```
2. **Setup**: open the folder `AMW-Media\apps\studio\windows` and double-click `SETUP_WINDOWS.bat`.
   It installs Python 3.12 and FFmpeg if missing (then asks you to run it again), installs the packages, asks for
   the data folder (Enter = `C:\Users\<you>\AMW_MEDIA_FACTORY_DATA`, or type e.g. `E:\AMW_MEDIA_FACTORY_DATA` for an
   external SSD) and a dashboard password (10+ characters), then runs the system check.
3. **Bring the VPS data** (once): copy `amw-studio-data.tar.gz` and its `.sha256` file to the laptop (same
   folder), double-click `RESTORE_MEDIA_FACTORY.bat`, drag the `.tar.gz` into the window, Enter, answer N.
4. **Start**: `START_MEDIA_FACTORY.bat` → the browser opens `http://127.0.0.1:8080` (user `owner`).
   **Stop**: `STOP_MEDIA_FACTORY.bat`. Unfinished jobs continue at the next start.
5. **Books**: copy PDFs into `<data folder>\BOOK_LIBRARY` → Dashboard → Books → *Scan for new books*.
   Optional licence note: `mybook.meta.json` next to `mybook.pdf` with `{"licence": "...", "source": "..."}`.
6. **Backup**: `BACKUP_MEDIA_FACTORY.bat` → zip + `.sha256` in `<data folder>\BACKUPS`; copy both to an external
   drive. The zip contains your API keys: keep it private, never upload it.
7. **Update**: `UPDATE_MEDIA_FACTORY.bat` (stops the app, `git pull`, packages, check).
8. **Problems**: `CHECK_SYSTEM.bat` shows OK/FAIL per item; the app log is `<data folder>\LOGS\studio.log`.

Paid AI keys stay on the Settings page of the dashboard (saved in the data folder, never in git).
