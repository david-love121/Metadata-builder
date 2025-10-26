## SAM Metadata Builder

Starter PyQt6 desktop application scaffolded with `uv`. The main window mirrors a
Figma mockup featuring an image preview pane and metadata entry form—ready for you
to hook into real functionality.

### Prerequisites

- Python 3.12 (managed automatically when using `uv`)
- [`uv`](https://github.com/astral-sh/uv) CLI installed on your system

### Quick start

Install dependencies and run the GUI:

```bash
uv sync
uv run python -m sam_metadata_builder.app
```

You can also use the existing entry point:

```bash
uv run python main.py
```

Or launch it via the console script that ships with the package:

```bash
uv run sam-metadata-builder
```

Once the window opens you can:

- Click **Choose file…** to load an image into the preview pane (common formats
	are supported).
- Enter the title, description, and short phrase using the stylized input cards
	on the right-hand side.
- Toggle the checkbox to control whether the item appears on the home page
	carousel.
- Review the **Example gallery** illustration beneath the inputs to see how
	your entries map onto the final metadata view.
- Pick an output directory with **Choose folder…** and press **Create metadata**
	to generate or update a `metadata.yaml` file alongside an `images/` subfolder
	containing a copy of the selected image renamed to match the title. Each
	subsequent run appends a new entry to the YAML file so you can build up a
	collection without losing earlier items.

The generated metadata includes the saved image path, the original source file
name, and the `displayCarousel` flag that reflects the checkbox state.

### Project layout

- `pyproject.toml` – project metadata and dependency declaration
- `main.py` – CLI entry point that launches the Qt application
- `sam_metadata_builder/app.py` – `MainWindow` implementation, styling, and GUI logic
- `sam_metadata_builder/__init__.py` – package exports for easy importing

### Next steps

- Wire the captured form inputs into your backend or save flow
- Add tests for non-GUI business logic using `uv run pytest`
- Configure packaging or distribution settings as your project grows
