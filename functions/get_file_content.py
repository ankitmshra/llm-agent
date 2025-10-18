import os
from functions.config import FILE_CHARACTERS_LIMIT
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description=f"Read File contents in the specified path, file contents size is constrained to {FILE_CHARACTERS_LIMIT} characters.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "filepath": types.Schema(
                type=types.Type.STRING,
                description="The filepath to read the contents from, relative to the working directory. If not provided, will return error",
            ),
        },
    ),
)


def get_file_content(working_directory, filepath):

    working_directory = os.path.abspath(working_directory)
    full_file_path = os.path.abspath(os.path.join(working_directory, filepath))
    if not full_file_path.startswith(working_directory):
        return f'Error: Cannot read "{filepath}" as it is outside the permitted working directory'
    if not os.path.exists(full_file_path):
        return f'Error: File not found or is not a regular file: "{filepath}"'
    if not os.path.isfile(full_file_path):
        return f'Error: File not found or is not a regular file: "{filepath}"'

    try:
        with open(full_file_path, "r") as file:
            content = file.read(FILE_CHARACTERS_LIMIT)
        if len(content) == FILE_CHARACTERS_LIMIT:
            content += f'[...File "{filepath}" truncated at 10000 characters]'
        return content
    except Exception as e:
        return f"Error: {str(e)}"
