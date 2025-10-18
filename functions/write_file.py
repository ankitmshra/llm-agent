import os
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "filepath": types.Schema(
                type=types.Type.STRING,
                description="The filepath to write the contents to, relative to the working directory. If not provided, will return error",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content to write to the specified file.",
            ),
        },
    ),
)


def write_file(working_directory, filepath, content):
    working_directory = os.path.abspath(working_directory)
    full_file_path = os.path.abspath(os.path.join(working_directory, filepath))
    if not full_file_path.startswith(working_directory):
        return (
            f'Error: Cannot write to "{filepath}" as it is outside the permitted working directory'
        )

    try:
        os.makedirs(os.path.dirname(full_file_path), exist_ok=True)
        with open(full_file_path, "w") as file:
            file.write(content)
        return f'Successfully wrote to "{filepath}" ({len(content)} characters written)'
    except Exception as e:
        return f"Error: {str(e)}"
