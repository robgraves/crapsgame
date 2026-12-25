import ast

with open("main.py", encoding="utf-8") as f:
    tree = ast.parse(f.read())

for node in tree.body:
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        args = [a.arg for a in node.args.args]
        calls = sorted({
            n.func.id for n in ast.walk(node)
            if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Name)
        })
        print(f"\n{node.lineno}: {node.name}({', '.join(args)})")
        print(f"  Calls: {', '.join(calls) or '(none)'}")
    elif isinstance(node, ast.ClassDef):
        print(f"\n{node.lineno}: class {node.name}")
