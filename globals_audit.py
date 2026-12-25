import ast

with open("main.py", encoding="utf-8") as f:
    tree = ast.parse(f.read())

print("=== MODULE-LEVEL VARIABLES ===")

for node in tree.body:
    if isinstance(node, (ast.Assign, ast.AnnAssign)):
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        for target in targets:
            if isinstance(target, ast.Name):
                print(f"{node.lineno}: {target.id}")

print("\n=== GLOBAL DECLARATIONS INSIDE FUNCTIONS ===")

for node in ast.walk(tree):
    if isinstance(node, ast.Global):
        print(f"Line {node.lineno}: {', '.join(node.names)}")
