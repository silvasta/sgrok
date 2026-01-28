import typer
from loguru import logger

from ..core.data import DataManager
from ..utils.log import logger_catch
from ..utils.print import printer

from ..core.grok import xAIFiles


def main() -> None:
    app()


app = typer.Typer(
    name="file",
    help="File management",
    no_args_is_help=True,
)


@app.callback()
def main_callback(ctx: typer.Context):
    printer.title(f"Welcome to {__name__}!", style="sub-title")


@app.command()
@logger_catch
def x_upload(ctx: typer.Context):
    """Upload files to xAI"""
    data: DataManager = ctx.obj["data"]
    printer.title("Start uploading files")
    files = xAIFiles(data)
    files.upload_files()


@app.command()
@logger_catch
def x_preview(ctx: typer.Context, id: str, length: int = 100):
    """Show content preview of uploaded file by id"""
    data: DataManager = ctx.obj["data"]
    printer.title("Start of file preview")
    files = xAIFiles(data)
    files.file_preview(id, length)


@app.command()
@logger_catch
def x_list(ctx: typer.Context):
    """Show upload files on xAI"""
    data: DataManager = ctx.obj["data"]
    printer.title("Start viewing files")
    files = xAIFiles(data)
    files.show_uploaded_files()


@app.command()
@logger_catch
def x_clear(ctx: typer.Context):
    """Delete all uploaded files"""
    data: DataManager = ctx.obj["data"]
    files = xAIFiles(data)
    printer.title("All files will be deleted", style="bold white on red")
    if input("Are you sure? (type 'yes' to confirm): ") == "yes":
        files.delete_uploaded_files()
    else:
        logger.warning("Abandoned delete all files")


if __name__ == "__main__":
    main()
