import os
import dotenv
import sys
from google import genai
from google.genai import types

from typing import List

from functions.get_files_info import schema_get_files_info, get_files_info
from functions.get_file_content import schema_get_file_content, get_file_content
from functions.write_file import schema_write_file, write_file
from functions.run_python_file import schema_run_python_file, run_python_file
from functions.config import WORKING_DIR as WORKDIR


def call_functions(function_call_part: types.FunctionCall, verbose: bool = False) -> types.Content:
    if function_call_part.args:
        print(f" - Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_call_part.name}")

    if function_call_part.name == "get_files_info":
        directory = function_call_part.args.get("directory", ".")
        result = get_files_info(WORKDIR, directory)
    elif function_call_part.name == "get_file_content":
        filepath = function_call_part.args.get("filepath", "")
        result = get_file_content(WORKDIR, filepath)
    elif function_call_part.name == "write_file":
        filepath = function_call_part.args.get("filepath", "")
        content = function_call_part.args.get("content", "")
        result = write_file(WORKDIR, filepath, content)
    elif function_call_part.name == "run_python_file":
        filepath = function_call_part.args.get("filepath", "")
        args = function_call_part.args.get("args", [])
        result = run_python_file(WORKDIR, filepath, args)
    else:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_call_part.name,
                    response={"error": f"Unknown function: {function_call_part.name}"},
                )
            ],
        )
    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_call_part.name,
                response={"result": result},
            )
        ],
    )


def cot(
    client: genai.Client,
    config: types.GenerateContentConfig,
    messages: List[types.Content],
    verbose: bool = False,
) -> List[types.Content]:
    mcopy = messages.copy()

    generated_content = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=mcopy,
        config=config,
    )

    if generated_content.function_calls:
        fcalls = generated_content.function_calls
        for i in fcalls:
            function_call_result = call_functions(i, verbose)
            mcopy.append(function_call_result)
            if not function_call_result.parts[0].function_response.response:
                mcopy.append(
                    types.Content(
                        role="tool",
                        parts=[types.Part(text="Function call did not return a response.")],
                    )
                )
                print("Error: Function call did not return a response.")

    else:
        mcopy.append(
            types.Content(
                role="model",
                parts=[types.Part(text=generated_content.text or "")],
            )
        )
        print(f"Model response: {generated_content.text or 'No response from model.'}")

    if verbose:
        print(f"Prompt tokens: {generated_content.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {generated_content.usage_metadata.candidates_token_count}")
    return mcopy


def main(user_prompt: str, verbose=False) -> str:

    client = genai.Client(api_key=api_key)

    if verbose:
        print(f"User prompt: {user_prompt}")

    system_prompt = """
    You are a helpful AI coding agent.

    When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

    - List files and directories

    All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
    """

    messages = [types.Content(role="user", parts=[types.Part(text=user_prompt)])]

    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_get_file_content,
            schema_write_file,
            schema_run_python_file,
        ]
    )
    config = types.GenerateContentConfig(
        tools=[available_functions], system_instruction=system_prompt
    )
    print("Starting interaction with the model...")

    i = 0
    while i < 20:
        print("----- New Iteration -----")
        messages = cot(client, config, messages, verbose)
        last_message = messages[-1]
        if last_message.role == "model" and all(
            part.function_response is None for part in last_message.parts
        ):
            print("Model has finished responding.")
            print("".join(part.text for part in last_message.parts if part.text))
            break
        i += 1


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python main.py '<text>' [OPTIONS]")
        sys.exit(1)
    dotenv.load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    input_text = sys.argv[1]
    verbose = "--verbose" in sys.argv
    main(input_text, verbose)
