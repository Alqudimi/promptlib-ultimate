from setuptools import setup, find_packages

setup(
    name="promptlib-ultimate",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "pydantic",
        "PySide6",
        "qtawesome",
        "qt-material",
        
        "typing-extensions",
        "jinja2",
        "typer",
        "tabulate",
    ],
    entry_points={
        "console_scripts": [
            "promptlib-cli=promptlib.cli.main:main",
            "promptlib-gui=promptlib.gui:main",
        ],
    },
    author="Abdulaziz Alqudimi",
    description="A professional Python library for managing LLM prompts with GUI, CLI, and Semantic Search",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    keywords="prompt engineering, llm, gui, pyside6",
    python_requires=">=3.8",
)
