import subprocess
import os

diagrams = [
    ("diagram_os_layers.mmd", "diagram_os_layers.png"),
    ("diagram_container_vs_vm.mmd", "diagram_container_vs_vm.png"),
    ("diagram_permissions.mmd", "diagram_permissions.png"),
    ("diagram_git_three_areas.mmd", "diagram_git_three_areas.png"),
    ("diagram_git_object_model.mmd", "diagram_git_object_model.png"),
    ("diagram_git_dag.mmd", "diagram_git_dag.png")
]

def render_diagram(input_file, output_file):
    print(f"Rendering {input_file} to {output_file}...")
    try:
        # Run mmdc (mermaid-cli) via npx
        result = subprocess.run(
            ['npx', '-y', '@mermaid-js/mermaid-cli', '-i', input_file, '-o', output_file, '-b', 'white', '-s', '3', '-w', '1200'],
            capture_output=True,
            text=True,
            shell=True
        )
        if result.returncode == 0:
            print(f"  [SUCCESS] Created {output_file}")
            return True
        else:
            print(f"  [ERROR] Failed rendering: {result.stderr}")
            return False
    except Exception as e:
        print(f"  [EXCEPTION] Error: {e}")
        return False

def main():
    success_count = 0
    for inp, out in diagrams:
        if os.path.exists(inp):
            if render_diagram(inp, out):
                success_count += 1
        else:
            print(f"  [WARN] Input file {inp} not found!")
            
    print(f"Rendering complete. Successfully rendered {success_count}/{len(diagrams)} diagrams.")

if __name__ == '__main__':
    main()
