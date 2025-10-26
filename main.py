from sam_metadata_builder import run_app


def main() -> None:
    """Launch the PyQt6 application."""

    exit_code = run_app()
    raise SystemExit(exit_code)


if __name__ == "__main__":
    main()
