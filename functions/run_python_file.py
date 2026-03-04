import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Execute python files in a specified directory relative to the working directory, providing exitcodes, STDOUT, and STDERR if available",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to run the file",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                ),
                description="Optional argument to add to running python file",
            )
        },
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        full_path_abs = os.path.abspath(working_directory)
        target = os.path.normpath(os.path.join(full_path_abs, file_path))
        valid_path = os.path.commonpath([full_path_abs, target]) == full_path_abs
        
        if not valid_path:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
            
        if not os.path.isfile(target):
            return f'Error: "{file_path}" does not exist or is not a regular file'
            
        if not target.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'
        
        command = ["python", target]
        
        if args:
            command.extend(args)
        
        result = subprocess.run(command, cwd=full_path_abs, capture_output=True, text=True, timeout=30)
        
        output = []
        if result.returncode != 0:
            output.append(f"Process exited with code {result.returncode}")
        
        if not result.stdout and not result.stderr:
            output.append(f"No output produced")
        
        if result.stdout:
            output.append(f"STDOUT:\n{result.stdout}")
        
        if result.stderr:
            output.append(f"STDERR:\n{result.stderr}")
            
        return "\n".join(output)

    except Exception as e:
        return f"Error: executing Python file: {e}"