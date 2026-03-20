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
        "sqlite3",
        "typing-extensions",
        "uuid",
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
