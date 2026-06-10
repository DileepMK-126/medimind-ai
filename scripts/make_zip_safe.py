import os
import zipfile

root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
zip_path = os.path.join(os.path.dirname(root), 'medimind-ai-clean.zip')
exclude_dirs = {'node_modules', '.next', '.git', '__pycache__', '.venv', 'venv'}
exclude_files = {'medimind-ai.zip', 'medimind-ai-clean.zip'}

with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
    for foldername, subfolders, filenames in os.walk(root):
        # Skip excluded directories
        parts = set(foldername.split(os.sep))
        if parts & exclude_dirs:
            continue
        for filename in filenames:
            if filename in exclude_files:
                continue
            file_path = os.path.join(foldername, filename)
            arcname = os.path.relpath(file_path, root)
            try:
                zf.write(file_path, arcname)
            except Exception as e:
                print(f"Skipping {file_path}: {e}")

print('ZIP created at', zip_path)
