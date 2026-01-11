import sys
sys.path.append('.')

# Read current main.py
with open('app/main.py', 'r') as f:
    content = f.read()

# Add import for export router
if 'from app.api.endpoints.export import router as export_router' not in content:
    # Find the imports section and add after other router imports
    lines = content.split('\n')
    new_lines = []
    for i, line in enumerate(lines):
        new_lines.append(line)
        if 'from app.api.endpoints.policies import router as policies_router' in line:
            new_lines.append('from app.api.endpoints.export import router as export_router')
    
    content = '\n'.join(new_lines)

# Add router inclusion
if 'app.include_router(export_router)' not in content:
    lines = content.split('\n')
    new_lines = []
    for i, line in enumerate(lines):
        new_lines.append(line)
        if 'app.include_router(policies_router)' in line:
            new_lines.append('app.include_router(export_router)')
    
    content = '\n'.join(new_lines)

# Update endpoints description
if '"upload": "/api/upload"' in content:
    content = content.replace(
        '"upload": "/api/upload"',
        '"upload": "/api/upload",\n            "export": "/api/export"'
    )

# Write back
with open('app/main.py', 'w') as f:
    f.write(content)

print("✅ main.py updated with export router")
