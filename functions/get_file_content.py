import os
from .config import MAX_CHARS

def get_file_content(working_directory, file_path: str):
    if file_path.startswith('..') or file_path.startswith('/'):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    
    try:
        with open(os.path.join(working_directory,file_path), "r") as f:
            file_content_string = f.read(MAX_CHARS)
            if len(file_content_string) == 10_000:
                file_content_string += f'[...File "{file_path}" truncated at 10000 characters]'
            return file_content_string
    except FileNotFoundError:
        return f'Error: File not found or is not a regular file: "{file_path}"'
    

schema_get_file_content = {
    "name": "get_file_content",
    "description": "Outputs the specified file contents as a string/text, constrained to the working directory.",
    "parameters": {
        "type": "object",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "The path to the file from the working directory.",
            },
        },
        "required": ["file_path"],
    },
}