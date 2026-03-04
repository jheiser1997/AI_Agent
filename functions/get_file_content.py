import os
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Read files in a specified directory relative to the working directory, utilizing a max read limit",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to read content from",
            ),
        },
    ),
)

def get_file_content(working_directory, file_path):
    try:
        full_path_abs = os.path.abspath(working_directory)
        target = os.path.normpath(os.path.join(full_path_abs, file_path))
        valid_path = os.path.commonpath([full_path_abs, target]) == full_path_abs
        
        if not valid_path:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        MAX_CHARACTERS = 10000
        with open(target, "r") as f:
            file_contents = f.read(MAX_CHARACTERS)
            if f.read(1):
                file_contents += f'[...File "{file_path}" truncated at {MAX_CHARACTERS} characters]'
                
        return file_contents
    
    except Exception as e:
        return f"Error: {e}"