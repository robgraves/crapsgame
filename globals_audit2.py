
import ast
from collections import defaultdict

SOURCE_FILE = "main.py"


class GlobalUsageVisitor(ast.NodeVisitor):
    """Analyze global variable reads and writes within a function."""

    def __init__(self):
        self.reads = set()
        self.writes = set()
        self.mutations = set()
        self.declared_globals = set()

    def visit_Global(self, node):
        self.declared_globals.update(node.names)

    def visit_Name(self, node):
        if isinstance(node.ctx, ast.Load):
            self.reads.add(node.id)
        elif isinstance(node.ctx, (ast.Store, ast.Del)):
            self.writes.add(node.id)

def visit_FunctionDef(self, node):
    for decorator in node.decorator_list:
        self.visit(decorator)

    for default in node.args.defaults:
        self.visit(default)

    for default in node.args.kw_defaults:
        if default is not None:
            self.visit(default)

    for statement in node.body:
        self.visit(statement)

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Lambda(self, node):
        # Lambda bodies belong to their own scope.
        return

    def visit_Attribute(self, node):
        # An attribute assignment can mutate an object without
        # rebinding the variable itself.
        if isinstance(node.ctx, (ast.Store, ast.Del)):
            for child in ast.walk(node.value):
                if isinstance(child, ast.Name):
                    self.mutations.add(child.id)
        self.generic_visit(node)

    def visit_Subscript(self, node):
        # Dictionary/list item assignment is a mutation.
        if isinstance(node.ctx, (ast.Store, ast.Del)):
            for child in ast.walk(node.value):
                if isinstance(child, ast.Name):
                    self.mutations.add(child.id)
        self.generic_visit(node)


def get_function_name(node):
    return node.name


with open(SOURCE_FILE, encoding="utf-8") as f:
    tree = ast.parse(f.read(), filename=SOURCE_FILE)


# --------------------------------------------------
# MODULE-LEVEL VARIABLES
# --------------------------------------------------

module_globals = set()

print("=== MODULE-LEVEL VARIABLES ===")

for node in tree.body:
    if isinstance(node, (ast.Assign, ast.AnnAssign)):
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]

        for target in targets:
            if isinstance(target, ast.Name):
                module_globals.add(target.id)
                print(f"{node.lineno}: {target.id}")


# --------------------------------------------------
# GLOBAL DECLARATIONS
# --------------------------------------------------

print("\n=== GLOBAL DECLARATIONS INSIDE FUNCTIONS ===")

for node in ast.walk(tree):
    if isinstance(node, ast.Global):
        print(f"Line {node.lineno}: {', '.join(node.names)}")


# --------------------------------------------------
# READ / WRITE ANALYSIS
# --------------------------------------------------

print("\n=== GLOBAL VARIABLE READ/WRITE ANALYSIS ===")

functions = []

for node in ast.walk(tree):
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        visitor = GlobalUsageVisitor()
        visitor.visit(node)

        # Only report variables that exist at module level.
        reads = visitor.reads & module_globals
        writes = visitor.writes & module_globals
        mutations = visitor.mutations & module_globals
        declared = visitor.declared_globals & module_globals

        if reads or writes or mutations or declared:
            functions.append(
                (node.lineno, node.name, reads, writes, mutations, declared)
            )


for lineno, name, reads, writes, mutations, declared in sorted(functions):

    print(f"\nFunction: {name}() (line {lineno})")

    all_vars = sorted(reads | writes | mutations | declared)

    for var in all_vars:
        is_read = var in reads
        is_written = var in writes
        is_mutated = var in mutations
        is_declared = var in declared

        if is_read and is_written:
            status = "READ + WRITE"
        elif is_written:
            status = "WRITE"
        elif is_read:
            status = "READ"
        elif is_mutated:
            status = "MUTATION"
        else:
            status = "DECLARED BUT UNUSED"

        declaration = "GLOBAL declared" if is_declared else "No global declaration"

        print(f"  {var}: {status} | {declaration}")

        if is_declared and is_read and not is_written:
            if not is_mutated:
                print("    -> Possible unnecessary global declaration")

        elif is_declared and not is_read and not is_written:
            print("    -> Global declaration may be unnecessary")


print("\n=== AUDIT COMPLETE ===")
