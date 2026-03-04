import sys
import os
import argparse
from prompts import system_prompt
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info
from functions.call_functions import call_functions, available_functions

def main():
    load_dotenv()
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    api_key = os.environ.get("GEMINI_API_KEY")
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    if api_key is None:
        raise RuntimeError("No api key found")

    client = genai.Client(api_key=api_key)
    
    
    
    
    for _ in range(20):
        response = client.models.generate_content(model="gemini-2.5-flash", contents=messages, config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt),)
        if response.usage_metadata is None:
            raise RuntimeError("failed api request...Please try again.")
        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)
        function_results = []
        if response.function_calls:
            for call in response.function_calls:
                result_content = call_functions(call, verbose=args.verbose)
                if not result_content.parts:
                    raise Exception("Empty parts list")
                if result_content.parts[0].function_response is None:
                    raise Exception("No function result")
                if result_content.parts[0].function_response.response is None:
                    raise Exception("No function result")
                function_results.append(result_content.parts[0])
                
                if args.verbose:
                    print(f"-> {result_content.parts[0].function_response.response}")
            tool_message = types.Content(
                    role="user",
                    parts=function_results
                )
            messages.append(tool_message)
        else:
            print(response.text)
            return
    print("Prompt was too difficult for the bot to figure out in time...")
    sys.exit(1)

if __name__ == "__main__":
    main()
