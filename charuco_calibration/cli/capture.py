#!/usr/bin/env python
"""CLI for live camera capture."""

import click
from pathlib import Path
from rich.console import Console

from ..config.board_config import CharucoBoardConfig
from ..config.calibration_config import CalibrationConfig
from ..core.capture import LiveCaptureCalibration
from ..utils.logger import setup_logging, get_logger


console = Console()
logger = get_logger(__name__)


@click.command()
@click.option(
    '--board-config', 
    type=click.Path(exists=True), 
    required=True,
    help='Path to board configuration JSON file'
)
@click.option(
    '--camera', 
    type=int, 
    default=0,
    help='Camera index'
)
@click.option(
    '--output-dir', 
    type=click.Path(), 
    default='data/images',
    help='Directory to save captured images'
)
@click.option(
    '--target-images', 
    type=int, 
    default=20,
    help='Number of images to capture'
)
@click.option(
    '--auto-capture', 
    is_flag=True,
    help='Enable automatic capture when board is detected'
)
@click.option(
    '--capture-delay', 
    type=float, 
    default=2.0,
    help='Delay between auto captures in seconds'
)
@click.option(
    '--camera-width',
    type=int,
    help='Camera width resolution'
)
@click.option(
    '--camera-height',
    type=int,
    help='Camera height resolution'
)
@click.option(
    '--verbose', '-v',
    is_flag=True,
    help='Enable verbose logging'
)
def main(
    board_config, camera, output_dir, target_images, auto_capture,
    capture_delay, camera_width, camera_height, verbose
):
    """Live camera capture for calibration."""
    # Setup logging
    log_level = "DEBUG" if verbose else "INFO"
    setup_logging(level=log_level)
    
    console.print("[bold blue]CharuCo Live Capture[/bold blue]")
    
    try:
        # Load board configuration
        board_config_obj = CharucoBoardConfig.load(Path(board_config))
        console.print(f"✓ Loaded board configuration: {board_config}")
        
        # Create calibration configuration
        cal_config = CalibrationConfig(
            target_images=target_images,
            auto_capture=auto_capture,
            capture_delay=capture_delay,
            camera_index=camera,
            camera_width=camera_width,
            camera_height=camera_height
        )
        
        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        console.print(f"✓ Output directory: {output_path}")
        
        # Create live capture session
        capture = LiveCaptureCalibration(
            board_config_obj, 
            cal_config, 
            camera, 
            output_path
        )
        
        # Start capture
        console.print("\n[bold green]Starting live capture session...[/bold green]")
        console.print("Controls:")
        console.print("  [cyan]SPACE[/cyan] - Capture image")
        console.print("  [cyan]C[/cyan]     - Toggle auto-capture")
        console.print("  [cyan]R[/cyan]     - Reset captured images")
        console.print("  [cyan]S[/cyan]     - Start calibration")
        console.print("  [cyan]Q/ESC[/cyan] - Quit")
        console.print()
        
        success = capture.start_capture(
            target_images=target_images,
            auto_capture=auto_capture,
            capture_delay=capture_delay
        )
        
        if success:
            console.print("\n[bold green]✓ Capture session completed![/bold green]")
            return 0
        else:
            console.print("\n[bold red]✗ Capture session failed![/bold red]")
            return 1
        
    except Exception as e:
        console.print(f"[bold red]✗ Error: {e}[/bold red]")
        logger.error(f"Capture failed: {e}", exc_info=True)
        raise click.ClickException(str(e))


if __name__ == "__main__":
    main()