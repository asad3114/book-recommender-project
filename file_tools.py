import os
import shutil
import zipfile
from pathlib import Path
from typing import List, Dict
from datetime import datetime, timedelta
from pypdf import PdfReader

HOME_DIR = Path.home()

# Automatically detect standard folders AND OneDrive-synced folders
_CANDIDATE_DIRS = [
    HOME_DIR / "Desktop",
    HOME_DIR / "Documents",
    HOME_DIR / "Downloads",
    HOME_DIR / "OneDrive" / "Desktop",
    HOME_DIR / "OneDrive" / "Documents",
    HOME_DIR / "OneDrive" / "Downloads",
]

SEARCH_DIRS: List[Path] = [p for p in _CANDIDATE_DIRS if p.exists()]

FILE_CATEGORIES: Dict[str, List[str]] = {
    "PDFs": [".pdf"],
    "Documents": [".doc", ".docx", ".txt", ".md", ".xlsx", ".csv", ".pptx"],
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg"],
    "Installers": [".exe", ".msi", ".dmg", ".pkg", ".deb", ".apk"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "Videos_Audio": [".mp4", ".mkv", ".mov", ".mp3", ".wav"],
    "Code": [".py", ".js", ".html", ".css", ".cpp", ".java", ".json"],
}


def find_matching_file(filename: str, allowed_exts: List[str] | None = None) -> Path | None:
    """Finds the best matching file across Desktop, Documents, Downloads, and OneDrive."""
    clean_name = (
        filename.lower()
        .replace("ultron", "")
        .replace("file", "")
        .replace("document", "")
        .replace("pdf", "")
        .strip()
    )
    if not clean_name:
        return None

    for base_path in SEARCH_DIRS:
        for root, _, files in os.walk(base_path):
            for file in files:
                if clean_name in file.lower():
                    candidate = Path(root) / file
                    if not allowed_exts or candidate.suffix.lower() in allowed_exts:
                        return candidate
    return None


def search_files(query: str, max_results: int = 10) -> str:
    query_lower = query.lower().replace("ultron", "").strip()
    if not query_lower:
        return "Please specify a filename or keyword to search for, Sir."

    matches = []
    for base_path in SEARCH_DIRS:
        for root, _, files in os.walk(base_path):
            for file in files:
                if query_lower in file.lower():
                    full_path = Path(root) / file
                    if full_path not in matches:
                        matches.append(full_path)
                    if len(matches) >= max_results:
                        break
            if len(matches) >= max_results:
                break

    if not matches:
        return f"No files matching '{query_lower}' were found on your system, Sir."

    result_lines = [f"Located {len(matches)} file matching '{query_lower}':"]
    for idx, path in enumerate(matches, 1):
        result_lines.append(f"{idx}. {path.name} in {path.parent.name}")
    return "\n".join(result_lines)


def organize_downloads() -> str:
    downloads_candidates = [p for p in SEARCH_DIRS if p.name.lower() == "downloads"]
    if not downloads_candidates:
        return "Downloads folder could not be located, Sir."

    moved_count = 0
    summary_counts: Dict[str, int] = {}

    for downloads_path in downloads_candidates:
        for item in downloads_path.iterdir():
            if item.is_dir() or item.name.startswith("."):
                continue

            ext = item.suffix.lower()
            target_category = "Others"
            for category, extensions in FILE_CATEGORIES.items():
                if ext in extensions:
                    target_category = category
                    break

            target_folder = downloads_path / target_category
            target_folder.mkdir(exist_ok=True)
            destination = target_folder / item.name

            if destination.exists():
                stem = item.stem
                counter = 1
                while destination.exists():
                    destination = target_folder / f"{stem}_{counter}{ext}"
                    counter += 1

            try:
                shutil.move(str(item), str(destination))
                moved_count += 1
                summary_counts[target_category] = summary_counts.get(target_category, 0) + 1
            except Exception as e:
                print(f"[Ultron File Error] Could not move {item.name}: {e}")

    if moved_count == 0:
        return "Your Downloads folder is already organized, Sir."

    breakdown = ", ".join(f"{count} into {cat}" for cat, count in summary_counts.items())
    return f"Sorted {moved_count} files in Downloads: {breakdown}."


def extract_document_text(filename: str, max_chars: int = 12000) -> dict:
    """
    Returns a dictionary with status, file_path, and extracted text.
    If text extraction is empty (scanned/handwritten PDF), returns status='SCANNED'
    so Gemini can read the PDF file directly via multimodal upload.
    """
    target_file = find_matching_file(filename, [".pdf", ".txt", ".md", ".py", ".csv"])
    if not target_file:
        return {"status": "NOT_FOUND", "message": f"I could not locate any file matching '{filename}', Sir."}

    try:
        extracted_text = ""
        if target_file.suffix.lower() == ".pdf":
            reader = PdfReader(str(target_file))
            for page in reader.pages:
                extracted_text += (page.extract_text() or "") + "\n"
                if len(extracted_text) >= max_chars:
                    break
        else:
            with open(target_file, "r", encoding="utf-8", errors="ignore") as f:
                extracted_text = f.read(max_chars)

        cleaned_text = extracted_text.strip()
        if not cleaned_text:
            return {"status": "SCANNED", "path": str(target_file), "name": target_file.name}

        return {
            "status": "OK",
            "path": str(target_file),
            "name": target_file.name,
            "content": cleaned_text[:max_chars],
        }
    except Exception as e:
        return {"status": "ERROR", "message": f"Error reading '{target_file.name}': {str(e)}"}


# =====================================================================
# BACKGROUND AUTOMATION ENGINE: LOG ARCHIVER & MEMORY ROTATOR
# =====================================================================
def run_log_cleanup_utility(target_dir=".", max_log_age_days=7, retention_count=5):
    """
    Sweeps workspace for error text dumps, log profiles, and locks down 
    redundant file tracking I/O metrics to optimize execution speeds.
    """
    archive_dir = os.path.join(target_dir, "backups_and_logs")
    os.makedirs(archive_dir, exist_ok=True)
    
    current_time = datetime.now()
    files_archived = []
    
    print("[Archiver]: Initiating workspace I/O and log profile sweep...")
    
    # Sweep target run files (.txt error logs, trace metrics)
    for file_name in os.listdir(target_dir):
        file_path = os.path.join(target_dir, file_name)
        if os.path.isdir(file_path):
            continue
            
        if file_name.endswith(".log") or (file_name.endswith(".txt") and "error" in file_name.lower()):
            file_mod_time = datetime.fromtimestamp(os.path.getmtime(file_path))
            if current_time - file_mod_time > timedelta(days=max_log_age_days):
                files_archived.append(file_path)
                
    # Compress identified historical data chunks into unified zip containers
    if files_archived:
        timestamp = current_time.strftime("%Y%m%d_%H%M%S")
        zip_name = f"ultron_archive_{timestamp}.zip"
        zip_path = os.path.join(archive_dir, zip_name)
        
        try:
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for file_to_zip in files_archived:
                    zipf.write(file_to_zip, os.path.basename(file_to_zip))
            for compressed_file in files_archived:
                os.remove(compressed_file)
            print(f"[Archiver Success]: Consolidated {len(files_archived)} log assets into {zip_name}.")
        except Exception as e:
            print(f"[Archiver Error]: Compression routine fault: {e}")
            return
            
    # Purge legacy archives exceeding strict file threshold boundaries
    try:
        existing_archives = [
            os.path.join(archive_dir, f) for f in os.listdir(archive_dir) 
            if f.startswith("ultron_archive_") and f.endswith(".zip")
        ]
        existing_archives.sort(key=os.path.getmtime, reverse=True)
        if len(existing_archives) > retention_count:
            for legacy_zip in existing_archives[retention_count:]:
                os.remove(legacy_zip)
                print(f"[Archiver Rotation]: Pruned legacy structural artifact: {os.path.basename(legacy_zip)}")
    except Exception as e:
        print(f"[Archiver Error]: Allocation cleanup loop interrupted: {e}")

