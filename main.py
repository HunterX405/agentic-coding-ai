import os, argparse, time
from dotenv import load_dotenv
from typing import List
from google import genai
from google.genai import types, errors
from prompts import SYSTEM_PROMPT
from functions.get_files_info import schema_get_files_info, get_files_info
from functions.get_file_content import schema_get_file_content, get_file_content
from functions.run_python_file import schema_run_python_file, run_python_file
from functions.write_file import schema_write_file, write_file

WORKING_DIRECTORY = "calculator"

def call_function(function_call_part: types.FunctionCall, verbose=False):
    functions = {'get_files_info': get_files_info, 
                 'get_file_content': get_file_content, 
                 'run_python_file': run_python_file, 
                 'write_file': write_file}
    
    if function_call_part.args:
        print(f" - Calling function: {function_call_part.name}({function_call_part.args})\n")
    else:
        print(f" - Calling function: {function_call_part.name}\n")

    if func := functions.get(function_call_part.name):
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_call_part.name,
                    response={"result": func(WORKING_DIRECTORY, **function_call_part.args)},
                )
            ],
        )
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



def main():
    parser = argparse.ArgumentParser(description="Chatbot", usage="uv main.py 'message prompt' [--verbose]")
    parser.add_argument("prompt", type=str, help="User prompt") # User prompt
    parser.add_argument("-v",  # Short option
                        "--verbose",  # Long option
                        action="store_true",  # Store True if the argument is present, False otherwise
                        help="Enable verbose output.")
    args: argparse.Namespace = parser.parse_args()

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    model = "gemini-2.5-flash"
    messages: List[types.Content] = [types.Content(role="user", parts=[types.Part(text=args.prompt)])]
    available_functions = types.Tool(function_declarations=[schema_get_files_info, 
                                                            schema_get_file_content,
                                                            schema_run_python_file,
                                                            schema_write_file
    ])
    config = types.GenerateContentConfig(tools=[available_functions], system_instruction=SYSTEM_PROMPT)

    iterations = 1
    while True:
        if iterations >= 20:
            break
        if args.verbose:
            print(f'\nIteration: {iterations} | User prompt: {args.prompt}\n')
        try:
            response: types.GenerateContentResponse = client.models.generate_content(
                model=model, 
                contents=messages,
                config=config
            )

            for candidates in response.candidates:
                messages.append(candidates.content)
        
            if args.verbose:
                if response.usage_metadata:
                    print(f"[Prompt tokens: {response.usage_metadata.prompt_token_count}, Response tokens: {response.usage_metadata.candidates_token_count}]")     
                else:
                    print("No usage metadata found in response")

            result_errors = []
            if calls := response.function_calls:
                for call in calls:
                    try:
                        result: types.Content = call_function(call, args.verbose)
                        messages.append(result)


                        print(f"-> {result.parts[0].function_response.response}")
                    except Exception:
                        result_errors.append(result.parts[0])

            else:
                print(response.text)
                break

            time.sleep(6)
            iterations += 1

        except errors.ClientError as e:
            if args.verbose:
                print(f'Error ({e.code}) : {e.message}\nSleeping for 10 seconds.')
                time.sleep(10)
                continue


if __name__ == "__main__":
    main()
