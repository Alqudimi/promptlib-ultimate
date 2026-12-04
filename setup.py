from setuptools import setup, find_packages

setup(
    name="promptlib-ultimate",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "pydantic>=2.0.0",
        "PySide6>=6.5.0",
        "qtawesome>=1.2.0",
        "qt-material>=2.14",
        "sentence-transformers>=2.2.0",
        "faiss-cpu>=1.7.0",
        "loguru>=0.7.0",
        "jinja2>=3.1.0",
        "typer>=0.9.0",
        "tabulate>=0.9.0",
        "typing-extensions>=4.5.0",
    ],
    entry_points={
        "console_scripts": [
            "promptlib-cli=promptlib.cli.main:main",
            "promptlib-gui=promptlib.gui:main",
        ],
    },
    author="Your Name",
    description="A powerful prompt management library with GUI and CLI",
    long_description=open("README.md", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    keywords="prompt engineering, llm, gui, pyside6",
    python_requires=">=3.8",
)
