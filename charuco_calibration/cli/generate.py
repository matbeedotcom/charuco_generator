#!/usr/bin/env python
"""CLI for CharuCo board generation."""

import click
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from ..config.board_config import CharucoBoardConfig
from ..core.board_generator import CharucoBoardGenerator
from ..utils.logger import setup_logging, get_logger


console = Console()
logger = get_logger(__name__)


@click.command()
@click.option(
    "--squares-x", 
    type=int, 
    default=7,
    help="Number of squares in X direction"
)
@click.option(
    "--squares-y", 
    type=int, 
    default=5,
    help="Number of squares in Y direction"
)
@click.option(
    "--square-length", 
    type=float, 
    default=0.04,
    help="Square side length in meters"
)
@click.option(
    "--marker-length", 
    type=float, 
    default=0.02,
    help="ArUco marker side length in meters"
)
@click.option(
    "--dictionary", 
    type=click.Choice(list(CharucoBoardGenerator.ARUCO_DICTS.keys())), 
    default="DICT_6X6_250",
    help="ArUco dictionary type"
)
@click.option(
    "--dpi", 
    type=int, 
    default=300,
    help="DPI for output image"
)
@click.option(
    "--margins", 
    type=float, 
    default=0.01,
    help="Board margins in meters"
)
@click.option(
    "--output", 
    type=click.Path(), 
    default="charuco_board.png",
    help="Output image filename"
)
@click.option(
    "--output-dir",
    type=click.Path(exists=False),
    default="data/boards",
    help="Output directory for generated files"
)
@click.option(
    "--pdf", 
    is_flag=True,
    help="Also save as PDF"
)
@click.option(
    "--display", 
    is_flag=True,
    help="Display the generated board"
)
@click.option(
    "--save-config", 
    type=click.Path(),
    help="Save configuration to JSON file"
)
@click.option(
    "--load-config", 
    type=click.Path(exists=True),
    help="Load configuration from JSON file"
)
@click.option(
    "--no-auto-dict",
    is_flag=True,
    help="Disable automatic dictionary selection"
)
@click.option(
    "--verbose", "-v",
    is_flag=True,
    help="Enable verbose logging"
)
def main(
    squares_x, squares_y, square_length, marker_length, dictionary,
    dpi, margins, output, output_dir, pdf, display, save_config,
    load_config, no_auto_dict, verbose
):
    """Generate CharuCo boards for camera calibration."""
    # Setup logging
    log_level = "DEBUG" if verbose else "INFO"
    setup_logging(level=log_level)
    
    console.print(Panel.fit("CharuCo Board Generator", style="bold blue"))
    
    try:
        # Load or create configuration
        if load_config:
            config = CharucoBoardConfig.load(Path(load_config))
            console.print(f"✓ Loaded configuration from: {load_config}")
        else:
            config = CharucoBoardConfig(
                squares_x=squares_x,
                squares_y=squares_y,
                square_length=square_length,
                marker_length=marker_length,
                dictionary=dictionary,
                dpi=dpi,
                margins=margins
            )
        
        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Save configuration if requested
        if save_config:
            config_path = output_path / save_config
            config.save(config_path)
            console.print(f"✓ Configuration saved to: {config_path}")
        
        # Generate board
        with console.status("[bold green]Generating board..."):
            generator = CharucoBoardGenerator(config, auto_select_dict=not no_auto_dict)
        
        # Get board info and display
        info = generator.get_board_info()
        _display_board_info(info)
        
        # Save board image
        image_path = output_path / output
        with console.status("[bold green]Saving board image..."):
            generator.save_board_image(image_path)
        console.print(f"✓ Board image saved to: {image_path}")
        
        # Save PDF if requested
        if pdf:
            pdf_path = image_path.with_suffix('.pdf')
            with console.status("[bold green]Generating PDF..."):
                generator.save_board_pdf(pdf_path)
            console.print(f"✓ Board PDF saved to: {pdf_path}")
        
        # Display if requested
        if display:
            try:
                import cv2
                board_image = generator.generate_board_image()
                
                # Scale for display
                scale = 800 / max(board_image.shape[:2])
                if scale < 1:
                    new_size = (int(board_image.shape[1] * scale), 
                               int(board_image.shape[0] * scale))
                    board_image = cv2.resize(board_image, new_size)
                
                cv2.imshow("CharuCo Board", board_image)
                console.print("Press any key to close the display window...")
                cv2.waitKey(0)
                cv2.destroyAllWindows()
            except Exception as e:
                console.print(f"[yellow]Warning: Could not display board: {e}[/yellow]")
        
        console.print("\n[bold green]✓ Board generation completed successfully![/bold green]")
        
    except Exception as e:
        console.print(f"[bold red]✗ Error: {e}[/bold red]")
        logger.error(f"Board generation failed: {e}", exc_info=True)
        raise click.ClickException(str(e))


def _display_board_info(info):
    """Display board information in a nice table."""
    table = Table(title="Board Information")
    table.add_column("Property", style="cyan")
    table.add_column("Value", style="green")
    
    for key, value in info.items():
        if key == "oversized" and value:
            continue  # Skip this, we'll handle it specially
        
        # Format the key nicely
        display_key = key.replace("_", " ").title()
        
        # Format the value
        if isinstance(value, float):
            display_value = f"{value:.4f}"
        else:
            display_value = str(value)
        
        table.add_row(display_key, display_value)
    
    console.print(table)
    
    # Show warning for oversized boards
    if info.get("oversized", False):
        warning_text = (
            f"⚠️  This is an oversized board using {info['unique_ids']} unique marker IDs "
            f"across {info['id_reuse_cycles']} cycles. Suitable for calibration but "
            f"may affect marker tracking applications."
        )
        console.print(Panel(warning_text, style="yellow", title="Oversized Board"))


if __name__ == "__main__":
    main()