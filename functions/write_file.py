import os
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="write to files in a specified directory relative to the working directory, creating parent directories when needed",
    parameters=types.Schema(
        required=["file_path", "content"],
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to write to, relative to the working directory",
                ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content to write to the file"
            )
        },
    ),
)

def write_file(working_directory, file_path, content):
    try:
        full_path_abs = os.path.abspath(working_directory)
        target = os.path.normpath(os.path.join(full_path_abs, file_path))
        valid_path = os.path.commonpath([full_path_abs, target]) == full_path_abs
        
        if not valid_path:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        
        if os.path.isdir(target):
            return f'Error: Cannot write to "{file_path}" as it is a directory'
            
        os.makedirs(os.path.dirname(target), exist_ok=True)
        
        with open(target, "w") as f:
            f.write(content)
        
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    
    except Exception as e:
        return f'Error: {e}'