#!/usr/bin/env python
"""Make signals imports optional in apps.py for migration generation."""
import os

apps_dir = r"C:\Users\pc\Desktop\HalalDelivery\backend\apps"

for entry in os.listdir(apps_dir):
    app_path = os.path.join(apps_dir, entry)
    if not os.path.isdir(app_path):
        continue
    
    apps_py = os.path.join(app_path, "apps.py")
    if not os.path.exists(apps_py):
        continue
    
    with open(apps_py, "r", encoding="utf-8") as f:
        content = f.read()
    
    if "        import apps." not in content or ".signals" not in content:
        continue
    
    lines = content.split('\n')
    new_lines = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('import apps.') and '.signals' in stripped:
            indent = line[:len(line) - len(line.lstrip())]
            new_lines.append(indent + 'try:')
            new_lines.append(indent + '    import apps.' + stripped.split('import apps.')[1])
            new_lines.append(indent + 'except ImportError:')
            new_lines.append(indent + '    pass')
        else:
            new_lines.append(line)
    
    with open(apps_py, "w", encoding="utf-8") as f:
        f.write('\n'.join(new_lines))
    
    print(f"Modified: {entry}/apps.py")
