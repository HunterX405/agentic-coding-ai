import os


def write_file(working_directory, file_path: str, content: str):
    if file_path.startswith('..') or file_path.startswith('/'):
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        
    
    with open(os.path.join(working_directory,file_path), "w") as f:
        f.write(content)

    return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'


schema_write_file = {
    "name": "write_file",
    "description": "Writes or overwrites the contents of the specified file, constrained to the working directory.",
    "parameters": {
        "type": "object",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "The path of the file to write to from the working directory.",
            },
            "content": {
                "type": "string",
                "description": "The text/content to write to the file.",
            },
        },
        "required": ["file_path", "content"],
    },
}