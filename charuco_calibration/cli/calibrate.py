#!/usr/bin/env python
"""CLI for camera calibration."""

import click
from pathlib import Path
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from ..config.board_config import CharucoBoardConfig
from ..config.calibration_config import CalibrationConfig
from ..core.calibrator import CameraCalibrator
from ..utils.logger import setup_logging, get_logger
from ..utils.file_utils import save_json, save_yaml, save_calibration_xml


console = Console()
logger = get_logger(__name__)


@click.command()
@click.argument('images_path', type=click.Path(exists=True))
@click.option(
    '--board-config', 
    type=click.Path(exists=True), 
    required=True,
    help='Path to board configuration JSON file'
)
@click.option(
    '--output', 
    type=click.Path(), 
    default='calibration_result.json',
    help='Output calibration file'
)
@click.option(
    '--format',
    type=click.Choice(['json', 'yaml', 'xml']),
    default='json',
    help='Output format'
)
@click.option(
    '--visualize', 
    is_flag=True,
    help='Visualize corner detection'
)
@click.option(
    '--undistort', 
    type=click.Path(exists=True),
    help='Test undistortion on specified image'
)
@click.option(
    '--min-images',
    type=int,
    default=3,
    help='Minimum number of successful images for calibration'
)
@click.option(
    '--min-corners',
    type=int,
    default=4,
    help='Minimum corners per image for detection'
)
@click.option(
    '--verbose', '-v',
    is_flag=True,
    help='Enable verbose logging'
)
def main(
    images_path, board_config, output, format, visualize, 
    undistort, min_images, min_corners, verbose
):
    """Calibrate camera using CharuCo boards."""
    # Setup logging
    log_level = "DEBUG" if verbose else "INFO"
    setup_logging(level=log_level)
    
    console.print("[bold blue]CharuCo Camera Calibration[/bold blue]")
    
    try:
        # Load board configuration
        with console.status("[bold green]Loading configuration..."):
            board_config_obj = CharucoBoardConfig.load(Path(board_config))
        
        console.print(f"✓ Loaded board configuration: {board_config}")
        
        # Create calibration configuration
        cal_config = CalibrationConfig(
            min_images_calibration=min_images,
            min_corners_detection=min_corners,
            show_detection=visualize
        )
        
        # Create calibrator
        with console.status("[bold green]Initializing calibrator..."):
            calibrator = CameraCalibrator(board_config_obj, cal_config)
        
        if calibrator.board is None:
            console.print("[bold red]✗ Error: Cannot calibrate oversized boards[/bold red]")
            raise click.ClickException("Oversized boards not supported for calibration")
        
        # Perform calibration
        images_path = Path(images_path)
        
        if images_path.is_file():
            # Single image - not suitable for calibration
            console.print("[bold red]✗ Error: Single image provided, need multiple images[/bold red]")
            raise click.ClickException("Calibration requires multiple images")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Calibrating camera...", total=None)
            result = calibrator.calibrate_from_directory(images_path, visualize)
        
        if result is None:
            console.print("[bold red]✗ Calibration failed![/bold red]")
            return 1
        
        # Save results
        output_path = Path(output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        if format == 'json':
            result.save(output_path)
        elif format == 'yaml':
            save_yaml(result.to_dict(), output_path.with_suffix('.yaml'))
        elif format == 'xml':
            save_calibration_xml(
                result.camera_matrix,
                result.distortion_coefficients,
                output_path.with_suffix('.xml')
            )
        
        console.print(f"✓ Calibration results saved to: {output_path}")
        
        # Display results
        result.print_summary(console)
        
        # Check calibration quality
        is_good, issues = result.is_good_calibration()
        if is_good:
            console.print("\n[bold green]✓ Calibration quality: GOOD[/bold green]")
        else:
            console.print("\n[bold yellow]⚠ Calibration quality issues:[/bold yellow]")
            for issue in issues:
                console.print(f"  • {issue}")
        
        # Test undistortion if requested
        if undistort:
            import cv2
            console.print(f"\n[bold cyan]Testing undistortion on: {undistort}[/bold cyan]")
            
            test_image = cv2.imread(str(undistort))
            if test_image is not None:
                undistorted = calibrator.undistort_image(test_image, result)
                
                # Save undistorted image
                undistort_path = Path(undistort)
                output_undistort = undistort_path.stem + "_undistorted" + undistort_path.suffix
                cv2.imwrite(output_undistort, undistorted)
                console.print(f"✓ Undistorted image saved to: {output_undistort}")
                
                # Show comparison if display available
                try:
                    from ..utils.visualization import create_calibration_visualization
                    
                    comparison = create_calibration_visualization(
                        test_image, undistorted, "Calibration Test"
                    )
                    
                    # Scale for display
                    scale = 1200 / max(comparison.shape[:2])
                    if scale < 1:
                        new_size = (int(comparison.shape[1] * scale),
                                  int(comparison.shape[0] * scale))
                        comparison = cv2.resize(comparison, new_size)
                    
                    cv2.imshow("Original vs Undistorted", comparison)
                    console.print("Press any key to close the comparison window...")
                    cv2.waitKey(0)
                    cv2.destroyAllWindows()
                    
                except Exception as e:
                    console.print(f"[yellow]Warning: Could not display comparison: {e}[/yellow]")
            else:
                console.print(f"[yellow]Warning: Could not load test image: {undistort}[/yellow]")
        
        console.print("\n[bold green]✓ Calibration completed successfully![/bold green]")
        return 0
        
    except Exception as e:
        console.print(f"[bold red]✗ Error: {e}[/bold red]")
        logger.error(f"Calibration failed: {e}", exc_info=True)
        raise click.ClickException(str(e))


if __name__ == "__main__":
    main()