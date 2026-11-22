import os

from dotenv import load_dotenv

load_dotenv()  # reads .env into environment variables


def main() -> None:
    key = os.getenv("ANTHROPIC_API_KEY")
    if key:
        print(f"ANTHROPIC_API_KEY is set: {key[:3]}...")
    else:
        print("ANTHROPIC_API_KEY is missing")



if __name__ == "__main__":
    main()
