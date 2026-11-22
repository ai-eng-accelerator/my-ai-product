import os

from dotenv import load_dotenv

load_dotenv()  # reads .env into environment variables


def main():
    key = os.getenv("ANTHROPIC_API_KEY")
    if key:
        print("ANTHROPIC_API_KEY is set")
    else:
        print("ANTHROPIC_API_KEY is missing")



if __name__ == "__main__":
    main()
