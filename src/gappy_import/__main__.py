"""
Allow running the package as a module: python -m gappy_import
モジュールとしてパッケージを実行可能にする: python -m gappy_import
"""

from .cli import main

if __name__ == "__main__":
    exit(main())
